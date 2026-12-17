from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import runpy, json, threading, sys

ROOT=Path(__file__).resolve().parents[1]
API=ROOT/"api"/"v1"
DETAILS=API/"repositories"/"details"
DOCS=API/"repositories"/"documentation"
NOW=datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00","Z")
ns=runpy.run_path(str(ROOT/"tools"/"enrich_repository_documentation.py"))
fetch_raw=ns["fetch_raw"]
sections_from=ns["sections_from"]
code_blocks=ns["code_blocks"]
EXTRA_CANDIDATES=[
 "LICENSE","LICENSE.md","LICENSE.txt","COPYING","COPYING.md","NOTICE","NOTICE.md","NOTICE.txt",
 "CHANGELOG","CHANGELOG.md","CHANGELOG.txt","CHANGES.md",
 "docs/INSTALL.md","docs/INSTALLATION.md","docs/GETTING_STARTED.md","docs/QUICKSTART.md",
 "docs/QUICK_START.md","docs/USAGE.md","docs/EXAMPLES.md","docs/FAQ.md","docs/API.md",
 "docs/API_REFERENCE.md",".github/CONTRIBUTING.md",".github/SECURITY.md"
]
WORKERS=16

def load(p): return json.loads(p.read_text(encoding="utf-8-sig"))
def save(p,d): p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

def enrich(detail_path):
    obj=load(detail_path); d=obj.get("data",{})
    full=d.get("fullName")
    if not full: return {"repo":detail_path.name,"extraFiles":0}
    doc_path=DOCS/(d["slug"]+".json")
    if not doc_path.exists(): return {"repo":detail_path.name,"extraFiles":0,"status":"no-doc"}
    doc_obj=load(doc_path); doc=doc_obj.get("data",doc_obj)
    if not doc.get("readmeAvailable"): return {"repo":detail_path.name,"extraFiles":0,"status":"no-readme"}
    branch=d.get("technicalSpecifications",{}).get("defaultBranch") or doc.get("defaultBranch") or "main"
    already={x.get("path") for x in doc.get("additionalDocuments",[])}
    additions=[]
    for path in EXTRA_CANDIDATES:
        if path in already: continue
        result=fetch_raw(full,branch,path)
        if result and result.get("content") and result["content"].strip():
            additions.append(result)
    if not additions:
        return {"repo":detail_path.name,"extraFiles":0}
    old=doc.get("additionalDocuments",[])
    for item in additions:
        old.append({"path":item["path"],"url":item["url"],"content":item["content"],
          "bytes":item["bytes"],"truncated":item["truncated"]})
    doc["additionalDocuments"]=old
    doc["checkedAt"]=NOW
    doc_obj["generatedAt"]=NOW
    save(doc_path,doc_obj)
    license_docs=[x for x in additions if x["path"].upper().split("/")[-1] in ("LICENSE","LICENSE.MD","LICENSE.TXT","COPYING","COPYING.MD")]
    if license_docs:
        chosen=license_docs[0]
        d.setdefault("license",{})["upstreamLicenseText"]={
          "path":chosen["path"],"url":chosen["url"],"content":chosen["content"],
          "truncated":chosen["truncated"],"checkedAt":NOW
        }
    changelogs=[x for x in additions if x["path"].upper().split("/")[-1].startswith(("CHANGELOG","CHANGES"))]
    if changelogs:
        d["releaseHistoryFromUpstream"]=[{"path":x["path"],"url":x["url"],"content":x["content"],"truncated":x["truncated"]} for x in changelogs]
    # Update documentation pointers and counts on the main repository page.
    d.setdefault("documentationContent",{})["additionalDocumentCount"]=len(old)
    d["documentationContent"]["additionalDocumentPaths"]=[x["path"] for x in old]
    d["documentationContent"]["checkedAt"]=NOW
    d.setdefault("upstreamDocumentation",{})["additionalDocuments"]=[
      {"name":x.get("path"),"url":x.get("url"),
       "contentPath":"/api/v1/repositories/documentation/"+doc_path.name,
       "truncated":x.get("truncated",False)} for x in old]
    d["upstreamDocumentation"]["allMarkdownSections"]=doc.get("sections",[])
    d["fullDescriptionFromUpstream"]["additionalDocuments"]=d["upstreamDocumentation"]["additionalDocuments"]
    if license_docs:
        d["license"]["sourceReference"]=license_docs[0]["url"]
    if changelogs:
        d["maintenance"]["changelogSourceUrl"]=changelogs[0]["url"]
    for x in additions:
        kind=x["path"].upper()
        label="Upstream "+x["path"]
        refs=d.setdefault("sourceReferences",[])
        if not any(r.get("url")==x["url"] for r in refs):
            refs.append({"type":label,"url":x["url"],"checkedAt":NOW})
    obj["generatedAt"]=NOW
    save(detail_path,obj)
    return {"repo":full,"extraFiles":len(additions),
      "licenseFiles":len(license_docs),"changelogs":len(changelogs)}

def main():
    files=sorted(DETAILS.glob("*.json"))
    results=[]; total=0; license_count=0; changelog_count=0
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        futures=[pool.submit(enrich,p) for p in files]
        for i,f in enumerate(as_completed(futures),1):
            try:
                row=f.result(); results.append(row)
                total+=row.get("extraFiles",0)
                license_count+=row.get("licenseFiles",0)
                changelog_count+=row.get("changelogs",0)
            except Exception as exc:
                results.append({"status":"error","error":str(exc)})
            if i%50==0:
                print("Processed",i,"/",len(files),"new docs",total,flush=True)
    out={"generatedAt":NOW,"repositoriesProcessed":len(files),"additionalDocumentsAdded":total,
      "licenseFilesAdded":license_count,"changelogFilesAdded":changelog_count,
      "results":results}
    save(ROOT/"research-source"/"additional-repository-docs-report.json",out)
    print("ADDITIONAL DOCUMENT IMPORT COMPLETE")
    print("Additional files:",total,"License files:",license_count,"Changelog files:",changelog_count)

if __name__=="__main__":
    main()
