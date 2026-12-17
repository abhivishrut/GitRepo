from pathlib import Path
from urllib.request import Request,urlopen
from datetime import datetime,timezone
import argparse,json,os
ROOT=Path(__file__).resolve().parents[1]; API=ROOT/"api"/"v1"
def fetch(url):
    h={"User-Agent":"Git1API-Metadata-Refresh/1.0","Accept":"application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN"): h["Authorization"]="Bearer "+os.environ["GITHUB_TOKEN"]
    with urlopen(Request(url,headers=h),timeout=20) as r: return json.loads(r.read().decode("utf-8"))
ap=argparse.ArgumentParser(description="Refresh public GitHub repository metadata snapshots.")
ap.add_argument("--slug",help="Refresh one repository slug; omit to refresh all")
a=ap.parse_args(); files=list((API/"repositories"/"details").glob("*.json"))
if a.slug: files=[p for p in files if p.stem==a.slug]
now=datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00","Z")
for p in files:
    obj=json.loads(p.read_text(encoding="utf-8")); d=obj.get("data",{}); full=d.get("fullName")
    if not full: continue
    try:
        r=fetch("https://api.github.com/repos/"+full)
        d["githubStatistics"].update({"stars":r.get("stargazers_count"),"forks":r.get("forks_count"),"watchers":r.get("subscribers_count"),
        "openIssuesAndPullRequests":r.get("open_issues_count"),"repositorySizeKb":r.get("size"),"lastPushAt":r.get("pushed_at"),
        "createdAt":r.get("created_at"),"updatedAt":r.get("updated_at"),"source":"GitHub REST API",
        "sourceUrl":"https://api.github.com/repos/"+full,"checkedAt":now})
        d["technicalSpecifications"].update({"primaryLanguage":r.get("language"),"defaultBranch":r.get("default_branch"),
        "visibility":r.get("visibility"),"archived":r.get("archived"),"fork":r.get("fork")})
        lic=r.get("license") or {}; d["license"].update({"name":lic.get("name"),"spdxId":lic.get("spdx_id"),"url":lic.get("url"),"verifiedAt":now if lic else None})
        d["maintenance"].update({"status":"archived" if r.get("archived") else "unknown","lastPushAt":r.get("pushed_at"),
        "archived":r.get("archived"),"lastVerifiedAt":now})
        obj["generatedAt"]=now; p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        print("Updated",full)
    except Exception as e: print("FAILED",full,str(e))
print("Run tools/generate_indexes.py after metadata refresh.")
