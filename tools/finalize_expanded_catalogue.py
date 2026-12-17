from pathlib import Path
from datetime import datetime, timezone
import json, subprocess, sys, re

ROOT=Path(__file__).resolve().parents[1]
API=ROOT/"api"/"v1"
NOW=datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00","Z")

def load(p): return json.loads(p.read_text(encoding="utf-8-sig"))
def save(p,d):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def env(data):
    return {"apiVersion":"1.0.0","success":True,"generatedAt":NOW,"data":data,"pagination":None,"metadata":{}}

def main():
    # Regenerate catalogue, search pages, category relationships and archive indexes.
    subprocess.run([sys.executable,str(ROOT/"tools"/"generate_indexes.py")],check=True)

    details_dir=API/"repositories"/"details"
    by_full={}
    by_id={}
    for p in details_dir.glob("*.json"):
        try:
            d=load(p)["data"]
            if d.get("fullName"):
                by_full[d["fullName"].lower()]= (d,p)
                by_id[d["id"]]=(d,p)
        except Exception: pass

    # Create one category collection for every category. Keep IDs as the canonical relationship.
    category_index=load(API/"categories"/"index.json")["data"]
    collection_rows=[]
    for cat in category_index.get("categories",[]):
        slug=cat["slug"]
        ids=cat.get("repositoryIds",[])
        cards=[]
        for rid in ids:
            match=by_id.get(rid)
            if not match: continue
            d,p=match
            stats=d.get("githubStatistics",{})
            cards.append({"repositoryId":rid,"fullName":d.get("fullName"),"name":d.get("name"),
              "shortDescription":d.get("shortDescription"),"primaryLanguage":d.get("technicalSpecifications",{}).get("primaryLanguage"),
              "stars":stats.get("stars"),"forks":stats.get("forks"),"license":d.get("license",{}).get("spdxId"),
              "images":d.get("images",{}),"repositoryUrl":d.get("repositoryUrl"),
              "detailPath":"/api/v1/repositories/details/"+p.name})
        cards.sort(key=lambda x:(x.get("stars") or 0),reverse=True)
        rel=f"repositories/collections/category-{slug}.json"
        save(API/rel,env({"collectionId":"category-"+slug,"title":cat["name"],
          "description":cat.get("description"),"categoryId":cat["id"],
          "selectionBasis":"GitHub public topic search candidates plus existing Git1 catalogue entries.",
          "selectionCheckedAt":NOW,"repositoryIds":[x["repositoryId"] for x in cards],
          "repositories":cards,"totalRepositories":len(cards)}))
        collection_rows.append({"categoryId":cat["id"],"name":cat["name"],"path":"/api/v1/"+rel,
          "repositoryCount":len(cards)})
    save(API/"repositories"/"collections"/"index.json",env({"collections":collection_rows,"totalCollections":len(collection_rows)}))

    # Link historical archive records to the richer category catalogue when a fullName matches.
    history_root=API/"historical-trending"
    repo_index_path=history_root/"repositories"/"index.json"
    if repo_index_path.exists():
        idx=load(repo_index_path)
        pages=idx["data"].get("pages",[])
        for page in pages:
            page_path=ROOT/page["path"].lstrip("/").replace("/", "\\")
            # Convert API-relative page path into the local API filesystem path.
            page_file=API/page["path"].replace("/api/v1/","")
            page_file=API / page_file
            if not page_file.exists(): continue
            obj=load(page_file)
            for row in obj.get("data",{}).get("repositories",[]):
                match=by_full.get(row.get("fullName","").lower())
                if match:
                    d,p=match
                    row["detailPath"]="/api/v1/repositories/details/"+p.name
                    row["catalogueMatch"]=True
                else:
                    row["catalogueMatch"]=False
            save(page_file,obj)

    # Add explicit history navigation without labelling third-party trending as Git1 editorial content.
    home_path=API/"app"/"home.json"
    home_obj=load(home_path)
    home=home_obj["data"]
    history_index=history_root/"archive-index.json"
    history_data=load(history_index)["data"] if history_index.exists() else {}
    home["historicalTrending"]={
      "title":"Historical GitHub Trending",
      "description":"Browse archived daily GitHub Trending snapshots. These are third-party historical records, not original Git1 Repo of the Day publications.",
      "archiveIndexPath":"/api/v1/historical-trending/archive-index.json",
      "repositoryIndexPath":"/api/v1/historical-trending/repositories/index.json",
      "availableSnapshotDays":history_data.get("availableSnapshotDays",0),
      "uniqueRepositories":history_data.get("uniqueRepositories",0),
      "totalRepositoryAppearances":history_data.get("totalRepositoryAppearances",0),
      "sourceRepositoryUrl":"https://github.com/hanishrao/trending-collection"
    }
    sections=home.setdefault("sections",[])
    sections=[s for s in sections if s.get("id")!="historical-trending"]
    sections.append({"id":"historical-trending","title":"Historical GitHub Trending",
      "description":"Explore language-wise repository rankings from archived daily snapshots.",
      "visible":True,"archiveIndexPath":"/api/v1/historical-trending/archive-index.json",
      "repositoryIndexPath":"/api/v1/historical-trending/repositories/index.json",
      "isThirdPartyHistoricalData":True})
    home["sections"]=sections
    home["categoryDiscoveryPath"]="/api/v1/metadata/category-discovery.json"
    home["categoryCollectionsPath"]="/api/v1/repositories/collections/index.json"
    home_obj["generatedAt"]=NOW
    save(home_path,home_obj)

    config_path=API/"app"/"config.json"
    config_obj=load(config_path)
    flags=config_obj["data"].setdefault("featureFlags",{})
    flags["historicalTrendingArchive"]=True
    flags["categoryRepositoryCollections"]=True
    flags["repositoryImageUrls"]=True
    config_obj["data"]["dataSources"]={
      "historicalTrending":"third-party archived GitHub Trending snapshots; not an official GitHub Repo of the Day list",
      "categoryCatalogue":"GitHub public Search API topic queries; popularity snapshot based on stars"
    }
    config_obj["generatedAt"]=NOW
    save(config_path,config_obj)

    nav_path=API/"app"/"navigation.json"
    nav_obj=load(nav_path)
    for item in nav_obj["data"].get("items",[]):
        if item.get("id")=="archive":
            item["subsections"]=[
              {"id":"git1-repo-of-the-day","title":"Git1 Repo of the Day","path":"/api/v1/archive/index.json"},
              {"id":"historical-trending","title":"Historical GitHub Trending","path":"/api/v1/historical-trending/archive-index.json"}
            ]
    nav_obj["generatedAt"]=NOW
    save(nav_path,nav_obj)

    # Keep historical statistics separate from the live editorial publication/archive statistics.
    if history_data:
        hist_summary={"coverageStart":history_data.get("coverageStart"),"coverageEnd":history_data.get("coverageEnd"),
          "calendarDaysRequested":history_data.get("calendarDaysRequested"),
          "availableSnapshotDays":history_data.get("availableSnapshotDays"),
          "missingSnapshotDays":history_data.get("missingSnapshotDays"),
          "totalRepositoryAppearances":history_data.get("totalRepositoryAppearances"),
          "uniqueRepositories":history_data.get("uniqueRepositories"),
          "trackedLanguageGroups":history_data.get("trackedLanguageGroups"),
          "sourceRepositoryUrl":history_data.get("sourceRepositoryUrl"),
          "officialGitHubRepoOfTheDayArchive":False}
        save(API/"metadata"/"historical-trending-statistics.json",env(hist_summary))
    stats_path=API/"metadata"/"data-statistics.json"
    stats_obj=load(stats_path)
    stats=stats_obj["data"]
    stats["historicalTrendingSnapshots"]=history_data.get("availableSnapshotDays",0)
    stats["historicalTrendingRepositoryAppearances"]=history_data.get("totalRepositoryAppearances",0)
    stats["historicalTrendingUniqueRepositories"]=history_data.get("uniqueRepositories",0)
    stats["categorySearchCandidates"]=len([p for p in details_dir.glob("*.json") if load(p).get("data",{}).get("isCategoryCatalogueEntry")])
    stats_obj["generatedAt"]=NOW
    save(stats_path,stats_obj)

    # Ensure categories page and collection counts are synchronized after relationships are enriched.
    print("Final catalogue:",len(by_id),"repository detail records")
    print("Category collections:",len(collection_rows))
    print("Historical snapshot days:",history_data.get("availableSnapshotDays",0))
    print("Historical unique repositories:",history_data.get("uniqueRepositories",0))
    print("Historical repository appearances:",history_data.get("totalRepositoryAppearances",0))

if __name__=="__main__":
    main()
