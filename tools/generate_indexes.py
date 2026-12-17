from pathlib import Path
from datetime import datetime, timezone
import json, re

ROOT = Path(__file__).resolve().parents[1]
API = ROOT / "api" / "v1"
NOW = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def envelope(data, pagination=None, metadata=None):
    return {"apiVersion":"1.0.0","success":True,"generatedAt":NOW,"data":data,
            "pagination":pagination,"metadata":metadata or {}}

# Read public catalogue records and normalize every GitHub link to the canonical
# full_name returned by GitHub, including repositories that have been transferred.
details = []
for path in sorted((API / "repositories" / "details").glob("*.json")):
    obj = load(path)
    data = obj.get("data", {})
    if data.get("contentStatus") != "published":
        continue
    canonical = data.get("fullName")
    repository_url = data.get("repositoryUrl") or ("https://github.com/" + canonical)
    branch = data.get("technicalSpecifications", {}).get("defaultBranch") or "main"
    for link in data.get("resources", []):
        kind = link.get("type")
        if kind == "github":
            link["url"] = repository_url
            link["verified"] = True
        elif kind == "readme":
            link["url"] = repository_url + "#readme"
        elif kind == "releases":
            link["url"] = repository_url + "/releases"
        elif kind == "issues":
            link["url"] = repository_url + "/issues"
        elif kind == "license" and data.get("license", {}).get("spdxId"):
            link["url"] = repository_url + "/blob/" + branch + "/LICENSE"
    stats = data.get("githubStatistics", {})
    stats["sourceUrl"] = "https://api.github.com/repos/" + canonical
    maintenance = data.get("maintenance", {})
    maintenance["securityAdvisoriesUrl"] = repository_url + "/security/advisories"
    contribution = data.get("contribution", {})
    contribution["goodFirstIssuesUrl"] = repository_url + "/contribute"
    contribution["issueReportingUrl"] = repository_url + "/issues"
    contribution["pullRequestUrl"] = repository_url + "/pulls"
    refs = data.get("sourceReferences", [])
    for ref in refs:
        if ref.get("type") == "GitHub repository metadata":
            ref["url"] = "https://api.github.com/repos/" + canonical
        elif ref.get("type") == "GitHub README":
            ref["url"] = repository_url + "#readme"
    obj["generatedAt"] = NOW
    save(path, obj)
    details.append(data)

by_id = {item["id"]: item for item in details}
for item in details:
    for alternative in item.get("alternatives", []):
        target = by_id.get(alternative.get("repositoryId"))
        if target:
            alternative["name"] = target["fullName"]
            alternative["repositoryUrl"] = target["repositoryUrl"]
    path = API / "repositories" / "details" / (item["slug"] + ".json")
    obj = load(path)
    save(path, obj)

# Repository summaries and paginated catalogue.
summaries = []
for data in details:
    ts = data.get("technicalSpecifications", {})
    stats = data.get("githubStatistics", {})
    summaries.append({
        "id": data["id"], "slug": data["slug"], "name": data["name"], "fullName": data["fullName"],
        "owner": data["owner"]["name"], "shortDescription": data["shortDescription"],
        "primaryLanguage": ts.get("primaryLanguage"), "categoryId": data["categoryId"], "categoryIds": [data["categoryId"]] + data.get("additionalCategoryIds", []), "images": data.get("images", {}),
        "repositoryType": data["repositoryType"], "difficulty": data["recommendedDeveloperLevel"],
        "tags": data.get("tags", []), "stars": stats.get("stars"), "forks": stats.get("forks"),
        "license": data.get("license", {}).get("spdxId"), "archived": ts.get("archived"),
        "metricsCheckedAt": stats.get("checkedAt"), "repositoryUrl": data["repositoryUrl"], "documentationPath": data.get("documentationContent", {}).get("documentationPath"), "documentationStatus": data.get("documentationContent", {}).get("status"), "codeExampleCount": data.get("documentationContent", {}).get("codeExampleCount", 0),
        "detailPath": "/api/v1/repositories/details/" + data["slug"] + ".json",
        "addedAt": data.get("firstAddedAt")
    })
summaries.sort(key=lambda row: (row["name"] or "").lower())
save(API / "repositories" / "index.json", envelope({"repositories":summaries,"totalRepositories":len(summaries)}))

page_size = 20
page_count = max(1, (len(summaries) + page_size - 1) // page_size)
for page in range(page_count):
    start = page * page_size
    rows = summaries[start:start + page_size]
    save(API / "repositories" / "pages" / f"page-{page+1:03}.json",
         envelope({"repositories":rows}, {"currentPage":page+1,"pageSize":page_size,
         "totalRecords":len(summaries),"totalPages":page_count,"hasNextPage":page+1<page_count,
         "hasPreviousPage":page>0,
         "nextPagePath":f"/api/v1/repositories/pages/page-{page+2:03}.json" if page+1<page_count else None,
         "previousPagePath":f"/api/v1/repositories/pages/page-{page:03}.json" if page>0 else None}))

# Refresh category-to-repository mappings.
for path in (API / "categories").glob("*.json"):
    if path.name == "index.json":
        continue
    obj = load(path)
    category = obj.get("data", {})
    if not isinstance(category, dict) or "id" not in category:
        continue
    category["repositoryIds"] = [item["id"] for item in details if item.get("categoryId") == category["id"] or category["id"] in item.get("additionalCategoryIds", [])]
    category["repositoryCount"] = len(category["repositoryIds"])
    obj["generatedAt"] = NOW
    save(path, obj)
categories = [load(path)["data"] for path in sorted((API / "categories").glob("*.json")) if path.name != "index.json"]
save(API / "categories" / "index.json", envelope({"categories":categories,"totalCategories":len(categories)}))

# Build the local search index from published catalogue entries only.
search_items = []
for data in details:
    ts = data.get("technicalSpecifications", {})
    fields = [data.get("name",""), data.get("fullName",""), data.get("shortDescription",""),
              data.get("fullDescription",""), data.get("editorialSummary","")]
    fields += data.get("tags", [])
    fields += data.get("overview", {}).get("intendedAudience", [])
    fields += [ts.get("primaryLanguage") or ""]
    text = re.sub(r"\s+", " ", " ".join(str(x) for x in fields).lower()).strip()
    search_items.append({"repositoryId":data["id"],"slug":data["slug"],"searchText":text,
      "categoryId":data["categoryId"],"categoryIds":[data["categoryId"]]+data.get("additionalCategoryIds",[]),"tags":data.get("tags",[]),"language":ts.get("primaryLanguage"),"documentationPath":data.get("documentationContent",{}).get("documentationPath"),
      "difficulty":data.get("recommendedDeveloperLevel"),"repositoryType":data.get("repositoryType"),
      "detailPath":"/api/v1/repositories/details/"+data["slug"]+".json"})
save(API / "search" / "index.json", envelope({"items":search_items,"totalRecords":len(search_items),
     "searchMode":"client-side-index","normalization":"lowercase whitespace-normalized text"}))
search_pages = max(1, (len(search_items) + page_size - 1) // page_size)
for page in range(search_pages):
    rows = search_items[page*page_size:(page+1)*page_size]
    save(API / "search" / "pages" / f"page-{page+1:03}.json",
         envelope({"items":rows},{"currentPage":page+1,"pageSize":page_size,"totalRecords":len(search_items),
         "totalPages":search_pages,"hasNextPage":page+1<search_pages,"hasPreviousPage":page>0,
         "nextPagePath":f"/api/v1/search/pages/page-{page+2:03}.json" if page+1<search_pages else None,
         "previousPagePath":f"/api/v1/search/pages/page-{page:03}.json" if page>0 else None}))

# Maintain a broad language filter list as well as languages found in this catalogue.
core_languages = ["Java","Kotlin","JavaScript","TypeScript","Python","Dart","Go","Rust","C","C++","C#",
                  "PHP","Ruby","Swift","HTML","CSS","Shell","PowerShell","SQL","Lua","R","Scala","Elixir"]
found_languages = {item.get("technicalSpecifications",{}).get("primaryLanguage") for item in details}
language_names = list(dict.fromkeys(core_languages + sorted(x for x in found_languages if x)))
language_slugs = {"C":"c","C++":"cpp","C#":"csharp","R":"r-language","JavaScript":"javascript",
                  "TypeScript":"typescript","PowerShell":"powershell"}
language_rows = []
for index, name in enumerate(language_names, 1):
    slug = language_slugs.get(name, re.sub(r"[^a-z0-9]+","-",name.lower()).strip("-"))
    language_rows.append({"id":"lang-"+slug,"name":name,"slug":slug,"iconName":"code",
      "displayColor":"#64748B","description":name+" projects and ecosystem repositories.",
      "officialWebsite":None,"documentationUrl":None,"displayOrder":index,"isActive":True})
save(API / "taxonomy" / "languages.json", envelope({"languages":language_rows,"totalLanguages":len(language_rows)}))

# Keep other taxonomy files, but refresh tag items from the current repository catalogue.
tag_names = sorted({tag for item in details for tag in item.get("tags", [])})
def taxonomy(items):
    return envelope({"items":[{"id":re.sub(r"[^a-z0-9]+","-",str(value).lower()).strip("-"),
      "name":value,"slug":re.sub(r"[^a-z0-9]+","-",str(value).lower()).strip("-"),
      "description":str(value)+" related repositories.","displayOrder":i,"isActive":True}
      for i,value in enumerate(items,1)],"total":len(items)})
save(API / "taxonomy" / "tags.json", taxonomy(tag_names))

# Automatically maintained collections; editorial collections keep their curated IDs.
for slug in ["recently-added","beginner-friendly","recently-updated"]:
    path = API / "repositories" / "collections" / (slug + ".json")
    if not path.exists():
        continue
    obj = load(path); d = obj.get("data", {})
    if slug == "recently-added":
        rows = sorted(details, key=lambda x:x.get("firstAddedAt") or "", reverse=True)
        d["repositoryIds"] = [x["id"] for x in rows]
    elif slug == "beginner-friendly":
        d["repositoryIds"] = [x["id"] for x in details if x.get("recommendedDeveloperLevel")=="beginner"]
    else:
        rows = sorted(details,key=lambda x:x.get("githubStatistics",{}).get("lastPushAt") or "",reverse=True)
        d["repositoryIds"] = [x["id"] for x in rows]
    d["generatedAt"] = NOW
    obj["generatedAt"] = NOW
    save(path,obj)

# Only genuinely published daily editions enter public daily and archive indexes.
published = []
for path in sorted((API / "daily").rglob("*.json")):
    if path.name == "index.json":
        continue
    data = load(path).get("data", {})
    if data.get("publicationStatus") == "published":
        published.append((data,path))
by_year = {}
for data,path in published:
    year,month,_ = data["date"].split("-")
    by_year.setdefault(year,{}).setdefault(month,[]).append({
      "date":data["date"],"featuredRepositoryId":data.get("featuredRepositoryId"),
      "totalRepositories":data.get("totalRepositories",len(data.get("repositories",[]))),
      "dailyPath":"/api/v1/daily/"+year+"/"+month+"/"+data["date"]+".json","publicationStatus":"published"})
for year,months in by_year.items():
    for month,entries in months.items():
        save(API/"archive"/year/(month+".json"),envelope({"year":int(year),"month":int(month),"editions":entries}))
year_rows = [{"year":int(year),"months":[{"month":int(month),"editionCount":len(entries),
  "path":f"/api/v1/archive/{year}/{month}.json"} for month,entries in sorted(months.items())]}
  for year,months in sorted(by_year.items())]
save(API/"archive"/"index.json",envelope({"years":year_rows,"totalYears":len(year_rows),"totalDates":len(published)}))
daily_rows = [{"date":d["date"],"featuredRepositoryId":d.get("featuredRepositoryId"),
  "totalRepositories":d.get("totalRepositories",len(d.get("repositories",[]))),
  "dailyPath":"/api/v1/daily/"+d["date"][:4]+"/"+d["date"][5:7]+"/"+d["date"]+".json"} for d,p in published]
save(API/"daily"/"index.json",envelope({"timezone":"Asia/Kolkata","publishedDates":daily_rows,"totalPublishedDates":len(daily_rows)}))

# Refresh the home summary without inventing a Repo of the Day for an unpublished date.
home_path = API / "app" / "home.json"
home_obj = load(home_path); home = home_obj["data"]
home["latestRepositories"] = summaries[:6]
if published:
    data,path = sorted(published,key=lambda item:item[0]["date"],reverse=True)[0]
    home["today"] = {"date":data["date"],"timezone":"Asia/Kolkata","publicationStatus":"published",
      "totalRepositories":data.get("totalRepositories",len(data.get("repositories",[]))),
      "featuredRepositoryId":data.get("featuredRepositoryId")}
    home["repoOfTheDay"] = next((x for x in summaries if x["id"]==data.get("featuredRepositoryId")),None)
    home["todaysOtherRepositories"] = [x for x in data.get("repositories",[]) if not x.get("isFeatured")]
home_obj["generatedAt"] = NOW
save(home_path,home_obj)

stats = {"repositories":len(details),"categories":len(categories),"publishedDailyEditions":len(published),
         "languages":len(language_rows),"generatedAt":NOW}
save(API/"metadata"/"data-statistics.json",envelope(stats))
print("Indexes regenerated:",len(details),"repositories;",len(published),"published daily editions;",
      len(language_rows),"language filters.")



