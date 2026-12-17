from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from urllib.parse import quote
import json, re, time, html, sys

ROOT=Path(__file__).resolve().parents[1]
API=ROOT/"api"/"v1"
DETAILS=API/"repositories"/"details"
DOCS=API/"repositories"/"documentation"
NOW=datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00","Z")
UA="Git1API-Documentation-Enricher/1.0"
MAX_BYTES=2*1024*1024
WORKERS=12
README_NAMES=["README.md","README.MD","readme.md","Readme.md","README.rst","readme.rst","README.txt","README"]
EXTRA_PATHS=["CONTRIBUTING.md","INSTALL.md","INSTALLATION.md","SECURITY.md","CHANGELOG.md","CODE_OF_CONDUCT.md","SUPPORT.md","docs/README.md"]
INSTALL_PATTERNS=[r"install",r"setup",r"getting started",r"get started",r"quick.?start",r"prerequisite",r"requirement",r"build(ing)?",r"deploy",r"run(ning)? locally",r"first steps"]
USAGE_PATTERNS=[r"usage",r"how to use",r"examples?",r"tutorial",r"quick.?start",r"getting started",r"get started",r"demo",r"basic use",r"using "]
CONFIG_PATTERNS=[r"config",r"environment",r"options",r"setting",r"customiz"]
FEATURE_PATTERNS=[r"features?",r"highlights?",r"overview",r"introduction",r"what is",r"why ",r"motivation",r"capabilities"]
CONTRIB_PATTERNS=[r"contribut"]
SECURITY_PATTERNS=[r"security",r"vulnerabilit",r"privacy"]
TROUBLE_PATTERNS=[r"troubleshoot",r"faq",r"known issues?",r"limitations?",r"caveats?"]
USECASE_PATTERNS=[r"use cases?",r"applications?",r"what can",r"who is this for",r"scenarios?"]

def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def save(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

def clean_markdown(text):
    text=re.sub(r"<!--.*?-->"," ",text,flags=re.S)
    text=re.sub(r"!\[[^\]]*\]\([^)]*\)"," ",text)
    text=re.sub(r"<img\b[^>]*>"," ",text,flags=re.I)
    text=re.sub(r"<[^>]+>"," ",text)
    text=re.sub(r"\[([^\]]+)\]\(([^)]+)\)",r"\1",text)
    text=re.sub(chr(96)+"{1,3}","",text)
    return re.sub(r"\s+"," ",html.unescape(text)).strip()

def fetch_raw(full,branch,path):
    safe_path="/".join(quote(part,safe="") for part in path.split("/"))
    url=f"https://raw.githubusercontent.com/{full}/{quote(branch,safe='')}/{safe_path}"
    req=Request(url,headers={"User-Agent":UA})
    for attempt in range(2):
        try:
            with urlopen(req,timeout=18) as response:
                raw=response.read(MAX_BYTES+1)
                truncated=len(raw)>MAX_BYTES
                raw=raw[:MAX_BYTES]
                return {"path":path,"url":url,"content":raw.decode("utf-8-sig",errors="replace"),
                        "bytes":len(raw),"truncated":truncated,"httpStatus":response.status}
        except HTTPError as exc:
            if exc.code==404: return None
            if exc.code in (429,500,502,503,504) and attempt==0:
                time.sleep(1.0); continue
            return None
        except Exception:
            if attempt==0: time.sleep(0.25); continue
            return None
    return None

def sections_from(markdown):
    lines=markdown.splitlines()
    heads=[]
    for i,line in enumerate(lines):
        m=re.match(r"^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$",line)
        if m: heads.append((i,len(m.group(1)),m.group(2).strip()))
    result=[]
    for idx,(start,level,title) in enumerate(heads):
        end=len(lines)
        for nxt in heads[idx+1:]:
            if nxt[1]<=level: end=nxt[0]; break
        body="\n".join(lines[start+1:end]).strip()
        result.append({"title":title,"level":level,"markdown":body,"plainText":clean_markdown(body)[:12000]})
    return result

def code_blocks(markdown):
    lines=markdown.splitlines()
    result=[]
    backticks=chr(96)*3
    i=0
    while i<len(lines):
        stripped=lines[i].lstrip()
        if stripped.startswith(backticks):
            fence=backticks
        elif stripped.startswith("~~~"):
            fence="~~~"
        else:
            i+=1; continue
        lang=stripped[len(fence):].strip().split(" ")[0] if stripped[len(fence):].strip() else "text"
        start=i+1; i+=1; body=[]
        while i<len(lines) and not lines[i].lstrip().startswith(fence):
            body.append(lines[i]); i+=1
        raw="\n".join(body)
        if raw.strip():
            result.append({"id":"code-"+str(len(result)+1),"language":lang,"code":raw[:30000],
                           "lineStart":start+1,"truncated":len(raw)>30000})
        i+=1
    return result

def select_sections(sections,patterns):
    return [{"title":s["title"],"level":s["level"],"markdown":s["markdown"],"plainText":s["plainText"]}
            for s in sections if any(re.search(p,s["title"].lower()) for p in patterns)]

def task(path):
    obj=load(path); data=obj.get("data",{})
    full=data.get("fullName")
    if not full: return {"file":path.name,"status":"skipped"}
    branch=data.get("technicalSpecifications",{}).get("defaultBranch") or "main"
    readme=None
    for name in README_NAMES:
        readme=fetch_raw(full,branch,name)
        if readme: break
    additional=[]
    for name in EXTRA_PATHS:
        item=fetch_raw(full,branch,name)
        if item and item["content"].strip(): additional.append(item)
    doc_path=DOCS/((data.get("slug") or full.replace("/","-"))+".json")
    # Reuse verified, previously fetched upstream README content. This lets a later
    # incremental catalogue expansion enrich only newly-added or still-missing repos.
    if doc_path.exists():
        try:
            cached_obj=load(doc_path)
            cached_data=cached_obj.get("data",cached_obj)
            if cached_data.get("readmeAvailable") and cached_data.get("readme",{}).get("content"):
                data["documentationContent"]={"status":"readme-fetched",
                    "documentationPath":"/api/v1/repositories/documentation/"+doc_path.name,
                    "readmePath":cached_data.get("readme",{}).get("path"),
                    "readmeUrl":cached_data.get("readme",{}).get("url"),
                    "readmeBytes":cached_data.get("readme",{}).get("bytes"),
                    "readmeTruncated":cached_data.get("readme",{}).get("truncated",False),
                    "additionalDocumentCount":len(cached_data.get("additionalDocuments",[])),
                    "sectionCount":len(cached_data.get("sections",[])),
                    "codeExampleCount":len(cached_data.get("codeExamples",[])),"checkedAt":cached_data.get("checkedAt")}
                obj["generatedAt"]=NOW; save(path,obj)
                return {"file":path.name,"status":"readme-fetched","reused":True,
                    "bytes":cached_data.get("readme",{}).get("bytes",0),
                    "extras":len(cached_data.get("additionalDocuments",[])),
                    "sections":len(cached_data.get("sections",[])),
                    "codeExamples":len(cached_data.get("codeExamples",[])),"installSections":0}
        except Exception:
            pass
    if not readme:
        doc_record={"schemaVersion":"1.0.0","repositoryId":data.get("id"),"fullName":full,
          "repositoryUrl":data.get("repositoryUrl"),"checkedAt":NOW,"readmeAvailable":False,
          "additionalDocuments":[{"path":x["path"],"url":x["url"],"content":x["content"],"truncated":x["truncated"]} for x in additional],
          "sections":[],"codeExamples":[]}
        save(doc_path,doc_record)
        data["documentationContent"]={"status":"readme-not-found",
          "documentationPath":"/api/v1/repositories/documentation/"+doc_path.name,
          "readmeUrl":None,"additionalDocumentCount":len(additional),"checkedAt":NOW}
        obj["generatedAt"]=NOW; save(path,obj)
        return {"file":path.name,"status":"readme-not-found","extras":len(additional)}

    sections=sections_from(readme["content"])
    blocks=code_blocks(readme["content"])
    installs=select_sections(sections,INSTALL_PATTERNS)
    usages=select_sections(sections,USAGE_PATTERNS)
    configs=select_sections(sections,CONFIG_PATTERNS)
    features=select_sections(sections,FEATURE_PATTERNS)
    contrib=select_sections(sections,CONTRIB_PATTERNS)
    security=select_sections(sections,SECURITY_PATTERNS)
    trouble=select_sections(sections,TROUBLE_PATTERNS)
    usecases=select_sections(sections,USECASE_PATTERNS)
    intro_lines=[]
    for line in readme["content"].splitlines():
        s=line.strip()
        if not s or s.startswith("#") or s.startswith("<!--") or s.startswith("![") or s.startswith("[![") or s.startswith("<"):
            continue
        if s.startswith("|") or s.startswith("~~~") or s.startswith(chr(96)*3):
            continue
        intro_lines.append(clean_markdown(s))
        if len(" ".join(intro_lines))>=2200: break
    intro=" ".join(intro_lines)[:2200]
    description=data.get("shortDescription") or ""
    purpose=intro or description
    why={"title":"Why explore this repository?","upstreamDescription":description,
      "upstreamIntroduction":purpose,
      "editorialRationale":"The upstream repository describes a concrete developer project or tool. The purpose and scope shown here are taken from the repository description and README; evaluate suitability against your own requirements.",
      "sourceBacked":bool(purpose),"sourceFiles":[{"name":readme["path"],"url":readme["url"]}]}
    doc_record={"schemaVersion":"1.0.0","repositoryId":data.get("id"),"slug":data.get("slug"),
      "fullName":full,"repositoryUrl":data.get("repositoryUrl"),"defaultBranch":branch,"checkedAt":NOW,
      "readmeAvailable":True,
      "readme":{"path":readme["path"],"url":readme["url"],"bytes":readme["bytes"],
        "truncated":readme["truncated"],"content":readme["content"]},
      "additionalDocuments":[{"path":x["path"],"url":x["url"],"content":x["content"],
        "bytes":x["bytes"],"truncated":x["truncated"]} for x in additional],
      "sections":sections,"codeExamples":blocks}
    save(doc_path,doc_record)
    doc_url="/api/v1/repositories/documentation/"+doc_path.name
    data["documentationContent"]={"status":"readme-fetched","documentationPath":doc_url,
      "readmePath":readme["path"],"readmeUrl":readme["url"],"readmeBytes":readme["bytes"],
      "readmeTruncated":readme["truncated"],"additionalDocumentCount":len(additional),
      "additionalDocumentPaths":[x["path"] for x in additional],"sectionCount":len(sections),
      "codeExampleCount":len(blocks),"checkedAt":NOW}
    data["upstreamDocumentation"]={"readmeTitle":(re.search(r"^\s*#\s+(.+)$",readme["content"],re.M) or [None,""])[1],
      "readmeIntroduction":intro,"readmeSourceUrl":readme["url"],"readmeContentPath":doc_url,
      "additionalDocuments":[{"name":x["path"],"url":x["url"],"contentPath":doc_url,"truncated":x["truncated"]} for x in additional],
      "allMarkdownSections":sections}
    data["whyThisRepository"]=why
    data["useCasesFromUpstream"]=[{"title":s["title"],"description":s["plainText"],"source":"README"} for s in usecases if s["plainText"]]
    data["usageGuideFromUpstream"]=[{"title":s["title"],"description":s["plainText"],"source":"README"} for s in usages if s["plainText"]]
    data["installationGuideFromUpstream"]={"status":"found" if installs else "not-found-in-fetched-docs",
      "sections":installs,"sourceNote":"Sections are extracted from upstream README headings matching installation/setup/build/prerequisite patterns. Verify commands and version compatibility before running."}
    data["configurationGuideFromUpstream"]={"status":"found" if configs else "not-found-in-fetched-docs","sections":configs}
    data["featuresFromUpstream"]={"status":"found" if features else "not-found-in-fetched-docs","sections":features}
    data["troubleshootingFromUpstream"]={"status":"found" if trouble else "not-found-in-fetched-docs","sections":trouble}
    data["contributionGuideFromUpstream"]={"status":("found" if contrib or any(x["path"]=="CONTRIBUTING.md" for x in additional) else "not-found"),
      "readmeSections":contrib,
      "documents":[{"path":x["path"],"url":x["url"],"content":x["content"],"truncated":x["truncated"]} for x in additional if x["path"]=="CONTRIBUTING.md"]}
    data["securityInformationFromUpstream"]={"status":("found" if security or any(x["path"]=="SECURITY.md" for x in additional) else "not-found"),
      "readmeSections":security,
      "documents":[{"path":x["path"],"url":x["url"],"content":x["content"],"truncated":x["truncated"]} for x in additional if x["path"]=="SECURITY.md"]}
    data["codeExamplesFromUpstream"]=[{"id":x["id"],"language":x["language"],"code":x["code"],
      "source":"README","lineStart":x["lineStart"],"truncated":x["truncated"]} for x in blocks]
    data["installationGuide"]["upstreamDocumentationPath"]=doc_url
    data["installationGuide"]["upstreamSections"]=installs
    data["installationGuide"]["instructionsFromUpstream"]=bool(installs)
    data["installationGuide"]["note"]="Version-specific commands must be verified in the linked upstream documentation. This record does not independently execute installation commands."
    data.setdefault("editorial",{})["whyThisRepoSource"]={"text":why["editorialRationale"],
      "evidence":purpose,"sourceUrl":readme["url"],"isAIEditorialClaim":False}
    refs=data.setdefault("sourceReferences",[])
    if not any(x.get("type")=="Upstream README" for x in refs):
        refs.append({"type":"Upstream README","url":readme["url"],"checkedAt":NOW})
    for doc in additional:
        if not any(x.get("url")==doc["url"] for x in refs):
            refs.append({"type":"Upstream "+doc["path"],"url":doc["url"],"checkedAt":NOW})
    obj["generatedAt"]=NOW; save(path,obj)
    return {"file":path.name,"status":"readme-fetched","bytes":readme["bytes"],
      "extras":len(additional),"sections":len(sections),"codeExamples":len(blocks),"installSections":len(installs)}

def main():
    files=sorted(DETAILS.glob("*.json"))
    print("Enriching upstream documentation for",len(files),"repository records.",flush=True)
    results=[]; issues=[]
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        futures={pool.submit(task,path):path for path in files}
        for i,future in enumerate(as_completed(futures),1):
            try:
                row=future.result(); results.append(row)
                if row["status"]!="readme-fetched": issues.append(row)
            except Exception as exc:
                issues.append({"file":futures[future].name,"status":"error","reason":str(exc)})
            if i%25==0:
                print(f"Processed {i}/{len(files)}; README fetched={sum(1 for x in results if x['status']=='readme-fetched')}; issues={len(issues)}.",flush=True)
    fetched=[x for x in results if x["status"]=="readme-fetched"]
    report={"generatedAt":NOW,"repositoriesRequested":len(files),"readmeFetched":len(fetched),
      "readmeMissingOrFailed":len(issues),"additionalDocumentsFetched":sum(x.get("extras",0) for x in fetched),
      "codeExamplesExtracted":sum(x.get("codeExamples",0) for x in fetched),
      "installationSectionsFound":sum(1 for x in fetched if x.get("installSections",0)>0),"issues":issues}
    save(ROOT/"research-source"/"repository-documentation-import-report.json",report)
    print("DOCUMENTATION ENRICHMENT COMPLETE")
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()


