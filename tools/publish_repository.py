from pathlib import Path
import argparse, json, shutil, subprocess, sys
from datetime import datetime
ROOT=Path(__file__).resolve().parents[1]; API=ROOT/"api"/"v1"
def load(p): return json.loads(p.read_text(encoding="utf-8"))
def save(p,d): p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
ap=argparse.ArgumentParser(description="Publish a Git1 repository and optionally add it to a daily edition.")
ap.add_argument("--file",required=True,help="Path to completed repository JSON")
ap.add_argument("--date",help="Publication date YYYY-MM-DD")
ap.add_argument("--featured",action="store_true",help="Mark as daily featured repository")
ap.add_argument("--publish",action="store_true",help="Mark repository/daily edition as published")
ap.add_argument("--overwrite",action="store_true",help="Back up and replace an existing detail file")
args=ap.parse_args()
src=Path(args.file); src=src if src.is_absolute() else (Path.cwd()/src).resolve()
obj=load(src); d=obj.get("data",obj)
required=["id","slug","name","fullName","repositoryUrl","shortDescription","categoryId"]
missing=[k for k in required if not d.get(k)]
if missing: raise SystemExit("Missing required fields: "+", ".join(missing))
d["contentStatus"]="published" if args.publish else d.get("contentStatus","draft")
target=API/"repositories"/"details"/(d["slug"]+".json")
if target.exists() and not args.overwrite: raise SystemExit("Repository file already exists. Use --overwrite only after reviewing it.")
for p in (API/"repositories"/"details").glob("*.json"):
    existing=load(p).get("data",{})
    if existing.get("id")==d["id"] and p!=target: raise SystemExit("Duplicate repository ID: "+d["id"])
    if (existing.get("fullName") or "").lower()==d["fullName"].lower() and p!=target: raise SystemExit("Duplicate GitHub repository: "+d["fullName"])
if target.exists():
    backup=ROOT/"backups"/"repository-overwrites"/target.name
    backup.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(target,backup)
payload=obj if "data" in obj else {"apiVersion":"1.0.0","success":True,"generatedAt":None,"data":d}
save(target,payload)
if args.date:
    datetime.strptime(args.date,"%Y-%m-%d")
    dp=API/"daily"/args.date[:4]/args.date[5:7]/(args.date+".json")
    daily=load(dp) if dp.exists() else {"apiVersion":"1.0.0","success":True,"generatedAt":None,
      "data":{"date":args.date,"title":"Today's Open Source Discoveries","description":"","timezone":"Asia/Kolkata",
      "publicationStatus":"draft","featuredRepositoryId":None,"totalRepositories":0,"repositories":[]}}
    dd=daily["data"]; rows=dd.setdefault("repositories",[])
    if any(x.get("repositoryId")==d["id"] for x in rows): raise SystemExit("Repository already exists in this edition.")
    if args.featured:
        for row in rows: row["isFeatured"]=False
        dd["featuredRepositoryId"]=d["id"]
    elif not dd.get("featuredRepositoryId") and not rows:
        dd["featuredRepositoryId"]=d["id"]; args.featured=True
    rows.append({"repositoryId":d["id"],"isFeatured":bool(args.featured),"displayOrder":len(rows)+1,
      "editorialHighlight":d.get("editorial",{}).get("whyRepoOfTheDay") or d.get("editorialSummary","")})
    dd["totalRepositories"]=len(rows)
    dd["publicationStatus"]="published" if args.publish and dd.get("featuredRepositoryId") else "draft"
    save(dp,daily)
subprocess.run([sys.executable,str(ROOT/"tools"/"generate_indexes.py")],check=True)
subprocess.run([sys.executable,str(ROOT/"tools"/"validate_api.py")],check=True)
print("Repository saved:",target)
