from pathlib import Path
import json
ROOT=Path(r"D:\Git1 Api")
API=ROOT/"api"/"v1"
doc_dir=API/"repositories"/"documentation"
renamed={}
for p in list(doc_dir.iterdir()):
    if p.is_file() and p.suffix=="":
        target=p.with_suffix(".json")
        if target.exists():
            print("EXISTS, keeping target:",target.name)
            continue
        p.rename(target)
        renamed[p.name]=target.name
print("RENAMED_DOC_FILES",len(renamed))
updated=0
for p in (API/"repositories"/"details").glob("*.json"):
    obj=json.loads(p.read_text(encoding="utf-8-sig"))
    d=obj.get("data",{})
    changed=False
    for key in ["documentationContent"]:
        block=d.get(key,{})
        val=block.get("documentationPath")
        if val and not val.endswith(".json"):
            block["documentationPath"]=val+".json"; changed=True
    up=d.get("upstreamDocumentation",{})
    val=up.get("readmeContentPath")
    if val and not val.endswith(".json"):
        up["readmeContentPath"]=val+".json"; changed=True
    for x in up.get("additionalDocuments",[]):
        val=x.get("contentPath")
        if val and not val.endswith(".json"):
            x["contentPath"]=val+".json"; changed=True
    guide=d.get("installationGuide",{})
    val=guide.get("upstreamDocumentationPath")
    if val and not val.endswith(".json"):
        guide["upstreamDocumentationPath"]=val+".json"; changed=True
    if changed:
        p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        updated+=1
print("UPDATED_DETAIL_LINKS",updated)
