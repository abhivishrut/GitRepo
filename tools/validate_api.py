from pathlib import Path
import json, re, sys
ROOT=Path(__file__).resolve().parents[1]; API=ROOT/"api"/"v1"
errors=[]; warnings=[]
def load(p):
    try: return json.loads(p.read_text(encoding="utf-8"))
    except Exception as e: errors.append(f"{p.relative_to(ROOT)}: invalid JSON: {e}"); return None
for p in ROOT.rglob("*.json"):
    if "backups" in p.parts: continue
    load(p)
repos={}
for p in (API/"repositories"/"details").glob("*.json"):
    obj=load(p)
    if not obj: continue
    d=obj.get("data",{}); rid=d.get("id")
    if rid in repos: errors.append(f"duplicate repository id: {rid}")
    repos[rid]=d
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*",d.get("slug","")): errors.append(f"invalid slug: {p}")
for p in (API/"daily").rglob("*.json"):
    if p.name=="index.json": continue
    obj=load(p)
    if not obj: continue
    d=obj.get("data",{})
    if d.get("publicationStatus")=="published":
        rows=d.get("repositories",[]); featured=[x for x in rows if x.get("isFeatured")]
        if len(featured)!=1: errors.append(f"{p}: published edition must have exactly one featured item")
        if d.get("featuredRepositoryId") not in [x.get("repositoryId") for x in rows]: errors.append(f"{p}: featuredRepositoryId missing from edition")
        for x in rows:
            if x.get("repositoryId") not in repos: errors.append(f"{p}: missing repository {x.get('repositoryId')}")
for p in (API/"categories").glob("*.json"):
    obj=load(p)
    if not obj: continue
    d=obj.get("data",{})
    if isinstance(d,dict):
        for rid in d.get("repositoryIds",[]):
            if rid not in repos: errors.append(f"{p}: unknown repository id {rid}")
for p in API.rglob("*.json"):
    obj=load(p)
    if isinstance(obj,dict) and not all(k in obj for k in ("apiVersion","success","generatedAt","data")):
        errors.append(f"{p.relative_to(ROOT)}: missing standard API envelope")
if errors:
    print("VALIDATION FAILED")
    for x in errors: print("ERROR:",x)
else: print("VALIDATION PASSED")
print(f"Repositories checked: {len(repos)}")
print(f"Errors: {len(errors)} | Warnings: {len(warnings)}")
sys.exit(1 if errors else 0)
