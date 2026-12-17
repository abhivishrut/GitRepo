from pathlib import Path
import json, runpy, sys
ROOT=Path(__file__).resolve().parents[1]
API=ROOT/"api"/"v1"
ns=runpy.run_path(str(ROOT/"tools"/"enrich_repository_documentation.py"))
fetch_raw=ns["fetch_raw"]
sections_from=ns["sections_from"]
code_blocks=ns["code_blocks"]
select_sections=ns["select_sections"]
patterns={k:ns[k] for k in ["INSTALL_PATTERNS","USAGE_PATTERNS","CONFIG_PATTERNS","FEATURE_PATTERNS",
                             "CONTRIB_PATTERNS","SECURITY_PATTERNS","TROUBLE_PATTERNS","USECASE_PATTERNS"]}
DOCS=API/"repositories"/"documentation"
DETAILS=API/"repositories"/"details"
NOW=__import__("datetime").datetime.now(__import__("datetime").timezone.utc).replace(microsecond=0).isoformat().replace("+00:00","Z")
def load(p): return json.loads(p.read_text(encoding="utf-8-sig"))
def save(p,d): p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def envelope(data): return {"apiVersion":"1.0.0","success":True,"generatedAt":NOW,"data":data,"pagination":None,"metadata":{}}

targets=[
 {"detail":"jetbrains-kotlin.json","primary":"ReadMe.md",
  "extras":["ChangeLog.md","CODE_OF_CONDUCT.md","SECURITY.md","AGENTS.md"]},
 {"detail":"ocornut-imgui.json","primary":"docs/README.md",
  "extras":["docs/CONTRIBUTING.md","docs/SECURITY.md","docs/FAQ.md","docs/EXAMPLES.md","docs/BACKENDS.md","docs/CHANGELOG.txt","LICENSE.txt"]}
]
for target in targets:
    detail_path=DETAILS/target["detail"]
    obj=load(detail_path); d=obj["data"]
    full=d["fullName"]; branch=d["technicalSpecifications"].get("defaultBranch") or "master"
    primary=fetch_raw(full,branch,target["primary"])
    if not primary:
        print("PRIMARY_README_FAILED",full,target["primary"]); continue
    extras=[]
    for name in target["extras"]:
        item=fetch_raw(full,branch,name)
        if item and item.get("content"): extras.append(item)
    sec=sections_from(primary["content"])
    blocks=code_blocks(primary["content"])
    install=select_sections(sec,patterns["INSTALL_PATTERNS"])
    usage=select_sections(sec,patterns["USAGE_PATTERNS"])
    config=select_sections(sec,patterns["CONFIG_PATTERNS"])
    features=select_sections(sec,patterns["FEATURE_PATTERNS"])
    contrib=select_sections(sec,patterns["CONTRIB_PATTERNS"])
    security=select_sections(sec,patterns["SECURITY_PATTERNS"])
    trouble=select_sections(sec,patterns["TROUBLE_PATTERNS"])
    usecases=select_sections(sec,patterns["USECASE_PATTERNS"])
    intro=[]
    for line in primary["content"].splitlines():
        s=line.strip()
        if not s or s.startswith("#") or s.startswith("<") or s.startswith("!") or s.startswith("|") or s.startswith(chr(96)*3): continue
        intro.append(ns["clean_markdown"](s))
        if len(" ".join(intro))>2200: break
    intro_text=" ".join(intro)[:2200]
    old_obj=load(DOCS/(d["slug"]+".json")); old_doc=old_obj.get("data",old_obj)
    existing_extras=old_doc.get("additionalDocuments",[])
    all_extras=[]
    already=set()
    for x in existing_extras+extras:
        if x["path"]==primary["path"] or x["path"] in already: continue
        already.add(x["path"]); all_extras.append(x)
    doc_data={"schemaVersion":"1.0.0","repositoryId":d["id"],"slug":d["slug"],"fullName":full,
      "repositoryUrl":d["repositoryUrl"],"defaultBranch":branch,"checkedAt":NOW,"readmeAvailable":True,
      "readme":{"path":primary["path"],"url":primary["url"],"bytes":primary["bytes"],
        "truncated":primary["truncated"],"content":primary["content"]},
      "additionalDocuments":[{"path":x["path"],"url":x["url"],"content":x["content"],
        "bytes":x.get("bytes",len(x["content"].encode("utf-8"))),"truncated":x.get("truncated",False)} for x in all_extras],
      "sections":sec,"codeExamples":blocks}
    doc_path=DOCS/(d["slug"]+".json")
    save(doc_path,envelope(doc_data))
    doc_url="/api/v1/repositories/documentation/"+doc_path.name
    d["documentationContent"]={"status":"readme-fetched","documentationPath":doc_url,
      "readmePath":primary["path"],"readmeUrl":primary["url"],"readmeBytes":primary["bytes"],
      "readmeTruncated":primary["truncated"],"additionalDocumentCount":len(all_extras),
      "additionalDocumentPaths":[x["path"] for x in all_extras],"sectionCount":len(sec),
      "codeExampleCount":len(blocks),"checkedAt":NOW}
    d["upstreamDocumentation"]={"readmeTitle":(ns["re"].search(r"^\s*#\s+(.+)$",primary["content"],ns["re"].M) or [None,""])[1],
      "readmeIntroduction":intro_text,"readmeSourceUrl":primary["url"],"readmeContentPath":doc_url,
      "additionalDocuments":[{"name":x["path"],"url":x["url"],"contentPath":doc_url,"truncated":x.get("truncated",False)} for x in all_extras],
      "allMarkdownSections":sec}
    d["whyThisRepository"]={"title":"Why explore this repository?","upstreamDescription":d.get("shortDescription"),
      "upstreamIntroduction":intro_text,"editorialRationale":"The upstream repository documentation is the basis for understanding its purpose and scope. Evaluate fit against your own requirements.",
      "sourceBacked":bool(intro_text or d.get("shortDescription")),"sourceFiles":[{"name":primary["path"],"url":primary["url"]}]}
    d["useCasesFromUpstream"]=[{"title":x["title"],"description":x["plainText"],"source":"README"} for x in usecases if x["plainText"]]
    d["usageGuideFromUpstream"]=[{"title":x["title"],"description":x["plainText"],"source":"README"} for x in usage if x["plainText"]]
    d["installationGuideFromUpstream"]={"status":"found" if install else "not-found-in-fetched-docs","sections":install}
    d["configurationGuideFromUpstream"]={"status":"found" if config else "not-found-in-fetched-docs","sections":config}
    d["featuresFromUpstream"]={"status":"found" if features else "not-found-in-fetched-docs","sections":features}
    d["troubleshootingFromUpstream"]={"status":"found" if trouble else "not-found-in-fetched-docs","sections":trouble}
    d["contributionGuideFromUpstream"]={"status":"found" if contrib or any(x["path"].endswith("CONTRIBUTING.md") for x in all_extras) else "not-found",
      "readmeSections":contrib,"documents":[{"path":x["path"],"url":x["url"],"content":x["content"]} for x in all_extras if x["path"].endswith("CONTRIBUTING.md")]}
    d["securityInformationFromUpstream"]={"status":"found" if security or any(x["path"].endswith("SECURITY.md") for x in all_extras) else "not-found",
      "readmeSections":security,"documents":[{"path":x["path"],"url":x["url"],"content":x["content"]} for x in all_extras if x["path"].endswith("SECURITY.md")]}
    d["codeExamplesFromUpstream"]=[{"id":x["id"],"language":x["language"],"code":x["code"],"source":"README",
      "lineStart":x["lineStart"],"truncated":x["truncated"]} for x in blocks]
    d["installationGuide"]["upstreamDocumentationPath"]=doc_url
    d["installationGuide"]["upstreamSections"]=install
    d["installationGuide"]["instructionsFromUpstream"]=bool(install)
    refs=d.setdefault("sourceReferences",[])
    refs=[x for x in refs if x.get("type")!="Upstream README"]
    refs.append({"type":"Upstream README","url":primary["url"],"checkedAt":NOW})
    for x in all_extras: refs.append({"type":"Upstream "+x["path"],"url":x["url"],"checkedAt":NOW})
    d["sourceReferences"]=refs
    obj["generatedAt"]=NOW
    save(detail_path,obj)
    print("ENRICHED",full,"sections",len(sec),"examples",len(blocks),"extraDocs",len(all_extras))

