from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from datetime import datetime, timezone, timedelta
from pathlib import Path
import json, re, time, os, sys, urllib.parse

ROOT=Path(__file__).resolve().parents[1]
API=ROOT/"api"/"v1"
NOW=datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00","Z")
CATEGORY_QUERIES=[
("ai-machine-learning","machine-learning"),
("android-development","android"),
("web-development","frontend"),
("backend-development","backend"),
("devops-cloud","devops"),
("developer-tools","developer-tools"),
("databases-storage","database"),
("cybersecurity","security"),
("programming-languages","compiler"),
("open-source-applications","self-hosted"),
("learning-resources","awesome-list"),
("apis-integrations","api"),
("ui-ux-design-tools","design-system"),
("automation-productivity","automation"),
("testing-quality-assurance","testing"),
("game-development","game-engine"),
("data-science","data-science"),
("blockchain-web3","blockchain"),
("networking-infrastructure","networking"),
("other","open-source"),
("android-development","android-library"),
("android-development","jetpack-compose"),
("android-development","android-architecture")
]
MIN_STARS=100
PER_CATEGORY=30
UA="Git1API-Category-Catalogue/1.0"

def get_json(url):
    headers={"User-Agent":UA,"Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28"}
    token=os.environ.get("GITHUB_TOKEN")
    if token: headers["Authorization"]="Bearer "+token
    req=Request(url,headers=headers)
    with urlopen(req,timeout=25) as response:
        return json.loads(response.read().decode("utf-8"))

def save_json(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

def slugify(value):
    return re.sub(r"[^a-z0-9]+","-",value.lower()).strip("-")

def env(data):
    return {"apiVersion":"1.0.0","success":True,"generatedAt":NOW,"data":data,"pagination":None,"metadata":{}}

def classify_type(item):
    text=" ".join([item.get("name") or "",item.get("description") or ""]).lower()
    topics=item.get("topics") or []
    if any(t in topics for t in ["framework","web-framework"]): return "framework"
    if any(t in topics for t in ["library","sdk"]): return "library"
    if any(k in text for k in ["command line","command-line"," cli ","terminal","command line interface"]): return "cli-tool"
    if any(k in text for k in ["framework"]): return "framework"
    if any(k in text for k in ["library","sdk","client for","toolkit"]): return "library"
    if any(k in text for k in ["awesome list","curated list","roadmap","cheatsheet","cheat sheet","books"]): return "learning-resource"
    return "application"

def maintenance_status(item):
    if item.get("archived"): return "archived"
    pushed=item.get("pushed_at")
    if not pushed: return "unknown"
    try:
        parsed=datetime.fromisoformat(pushed.replace("Z","+00:00"))
        age=datetime.now(timezone.utc)-parsed
        if age <= timedelta(days=180): return "active"
        if age <= timedelta(days=365): return "maintained"
        return "low-activity"
    except Exception:
        return "unknown"

def build_detail(item, category_slug, topic, query_url):
    full=item["full_name"]
    owner=item.get("owner") or {}
    owner_name=owner.get("login") or full.split("/")[0]
    name=item.get("name") or full.split("/")[-1]
    slug=slugify(full)
    repo_id="repo-"+slug
    url=item.get("html_url") or "https://github.com/"+full
    description=item.get("description") or ""
    branch=item.get("default_branch") or "main"
    avatar=owner.get("avatar_url")
    social=f"https://opengraph.githubassets.com/1/{full}"
    licence=item.get("license") or {}
    topics=item.get("topics") or []
    archived=bool(item.get("archived"))
    status=maintenance_status(item)
    primary=item.get("language")
    return {
      "apiVersion":"1.0.0","success":True,"generatedAt":NOW,
      "data":{
        "id":repo_id,"slug":slug,"name":name,
        "owner":{"name":owner_name,"type":owner.get("type"),"avatarUrl":avatar},
        "fullName":full,"repositoryUrl":url,"officialWebsite":item.get("homepage") or None,
        "shortDescription":description or "No GitHub description is available.",
        "fullDescription":description or "No GitHub description is available. Review the upstream README and documentation before relying on this entry.",
        "repositoryType":classify_type(item),"categoryId":"cat-"+category_slug,"additionalCategoryIds":[],
        "subcategoryIds":[],"tags":topics,"publicationDate":None,"firstAddedAt":NOW,"lastEditorialUpdate":None,
        "contentStatus":"published","isStarterCatalogEntry":False,"isCategoryCatalogueEntry":True,
        "contentCompletionStatus":"metadata-first-editorial-review-pending",
        "images":{"ownerAvatarUrl":avatar,"repositoryPreviewUrl":social,
          "repositoryPreviewType":"GitHub Open Graph generated image","ownerAvatarSource":"GitHub API owner.avatar_url",
          "checkedAt":NOW},
        "overview":{"whatIsIt":description or None,"whatItDoes":description or None,"problemSolved":None,
          "howItWorks":None,"intendedAudience":[],"upstreamReadmeUrl":url+"#readme",
          "editorialNote":"This catalogue record was selected from a category-specific public GitHub search. Review the upstream README before adding deeper editorial claims."},
        "editorial":{"whyRepoOfTheDay":None,
          "categorySelectionReason":f"Included in the {category_slug} category after a public GitHub topic search (topic:{topic}), sorted by stars.",
          "uniqueValue":None,"editorialComment":"Category discovery candidate; not designated as a Git1 Repo of the Day.",
          "selectionType":"category-search-candidate","dailyFeatured":False,
          "selectionCriteria":["Public GitHub repository","Not a fork","Not archived at retrieval time","At least the configured star threshold","Matched the category topic query"]},
        "features":[],"useCases":[],"benefits":[],"limitations":[],
        "technicalSpecifications":{"primaryLanguage":primary,"secondaryLanguages":[],"languageByteCounts":{},
          "frameworks":[],"libraries":[],"dependencies":[],"architecture":None,"supportedPlatforms":[],
          "runtimeRequirements":[],"minimumVersions":[],"packageManager":None,"buildSystem":None,
          "apiAvailability":None,"integrationMethods":[],"defaultBranch":branch,"visibility":item.get("visibility"),
          "archived":archived,"fork":bool(item.get("fork")),"topics":topics},
        "license":{"name":licence.get("name"),"spdxId":licence.get("spdx_id"),"url":licence.get("url"),
          "fileUrl":url+"/blob/"+branch+"/LICENSE" if licence else None,"verifiedAt":NOW if licence else None,
          "interpretation":"Exact SPDX value is taken from GitHub repository search metadata. Review the upstream LICENSE file for legal interpretation."},
        "githubStatistics":{"stars":item.get("stargazers_count"),"forks":item.get("forks_count"),
          "watchers":item.get("watchers_count"),"openIssuesAndPullRequests":item.get("open_issues_count"),
          "contributors":None,"repositorySizeKb":None,"lastPushAt":item.get("pushed_at"),
          "createdAt":item.get("created_at"),"updatedAt":item.get("updated_at"),"latestRelease":None,
          "source":"GitHub Search API snapshot","sourceUrl":query_url,"checkedAt":NOW},
        "installationGuide":{"prerequisites":[],"methods":[],"configuration":[],"firstRun":[],
          "verification":[],"troubleshooting":[],"note":"Installation steps are not included until checked against the upstream README/documentation."},
        "environmentConfiguration":{"required":[],"optional":[],"secretHandling":"Never commit API keys, passwords or access tokens."},
        "codeExamples":[],"apisAndSdks":{"available":None,"endpoints":[],"sdks":[],
          "note":"Not reviewed in this metadata-first catalogue entry."},
        "resources":[{"type":"github","label":"GitHub Repository","url":url,"verified":True},
          {"type":"readme","label":"README","url":url+"#readme","verified":True},
          {"type":"releases","label":"Releases","url":url+"/releases","verified":True},
          {"type":"issues","label":"Issues","url":url+"/issues","verified":True},
          {"type":"license","label":"License File","url":url+"/blob/"+branch+"/LICENSE","verified":bool(licence)}],
        "maintenance":{"status":status,"statusRule":"Archived is from GitHub archived=true; otherwise based on pushed_at age: <=180d active, 181-365d maintained, >365d low-activity; unknown when absent.",
          "lastPushAt":item.get("pushed_at"),"lastRelease":None,"archived":archived,
          "recentActivitySummary":None,"openIssuesAndPullRequests":item.get("open_issues_count"),
          "securityAdvisoriesUrl":url+"/security/advisories",
          "projectHealthNotes":"Metadata-based status only; not a security audit or a complete maintenance assessment.",
          "lastVerifiedAt":NOW},
        "contribution":{"canContribute":None,"contributingGuideUrl":None,"goodFirstIssuesUrl":url+"/contribute",
          "issueReportingUrl":url+"/issues","pullRequestUrl":url+"/pulls","codeOfConductUrl":None,
          "communityUrl":None,"maintainerInformation":None},
        "alternatives":[],"faqs":[],"editorialSummary":description or None,
        "recommendedDeveloperLevel":None,"learningValue":None,"practicalUsefulness":None,
        "lastEditorialReview":None,"dataVerificationDate":NOW,"contentRevision":1,
        "sourceReferences":[{"type":"GitHub Search API category query","url":query_url,"checkedAt":NOW},
          {"type":"Upstream repository","url":url,"checkedAt":NOW}],
        "categoryDiscovery":{"categoryId":"cat-"+category_slug,"githubTopic":topic,
          "query":query_url,"rankByStars":True,"minimumStars":MIN_STARS,"checkedAt":NOW}
      }
    }

def main():
    details_dir=API/"repositories"/"details"
    details_dir.mkdir(parents=True,exist_ok=True)
    existing={}
    for path in details_dir.glob("*.json"):
        try:
            data=json.loads(path.read_text(encoding="utf-8")).get("data",{})
            if data.get("fullName"): existing[data["fullName"].lower()]=path
        except Exception: pass

    category_rows={}
    collected={}
    errors=[]
    for idx,(category,topic) in enumerate(CATEGORY_QUERIES,1):
        q=f"topic:{topic} stars:>{MIN_STARS} fork:false archived:false"
        query_url="https://api.github.com/search/repositories?"+urllib.parse.urlencode(
          {"q":q,"sort":"stars","order":"desc","per_page":PER_CATEGORY})
        print(f"[{idx}/{len(CATEGORY_QUERIES)}] Searching {category} (topic:{topic})...",flush=True)
        result=None
        for attempt in range(4):
            try:
                result=get_json(query_url)
                break
            except HTTPError as exc:
                if exc.code==403 and attempt<3:
                    wait=65
                    reset=exc.headers.get("X-RateLimit-Reset")
                    if reset:
                        try: wait=max(2,int(reset)-int(time.time())+2)
                        except Exception: pass
                    print(f"Search rate limit. Waiting {wait}s.",flush=True)
                    time.sleep(wait)
                else:
                    errors.append({"category":category,"error":f"HTTP {exc.code}"})
                    break
            except Exception as exc:
                errors.append({"category":category,"error":str(exc)})
                break
        items=(result or {}).get("items",[])
        accepted=0
        rows=[]
        for item in items:
            full=(item.get("full_name") or "").strip()
            if not full or item.get("fork") or item.get("archived"): continue
            desc=(item.get("description") or "").lower()
            topics=item.get("topics") or []
            if any(word in desc or word in " ".join(topics) for word in ["hentai","porn","adult-content","stealer","keylogger","ransomware","botnet"]):
                continue
            key=full.lower()
            if key in existing:
                try:
                    path=existing[key]
                    obj=json.loads(path.read_text(encoding="utf-8"))
                    data=obj.get("data",{})
                    extras=data.setdefault("additionalCategoryIds",[])
                    cid="cat-"+category
                    if cid not in extras and data.get("categoryId")!=cid: extras.append(cid)
                    save_json(path,obj)
                    repo_id=data.get("id")
                except Exception:
                    repo_id=None
            elif key in collected:
                repo_id=collected[key]["data"]["id"]
                data=collected[key]["data"]
                extras=data.setdefault("additionalCategoryIds",[])
                cid="cat-"+category
                if cid not in extras and data.get("categoryId")!=cid: extras.append(cid)
            else:
                obj=build_detail(item,category,topic,query_url)
                path=details_dir/(obj["data"]["slug"]+".json")
                if path.exists():
                    path=details_dir/(obj["data"]["slug"]+"-"+slugify(full.split("/")[0])+".json")
                save_json(path,obj)
                existing[key]=path
                collected[key]=obj
                repo_id=obj["data"]["id"]
            if repo_id:
                rows.append({"repositoryId":repo_id,"fullName":full,"stars":item.get("stargazers_count"),
                  "language":item.get("language"),"description":item.get("description"),
                  "repositoryUrl":item.get("html_url"),"detailPath":"/api/v1/repositories/details/"+(existing[key].name if key in existing else slugify(full)+".json")})
                accepted+=1
        query_record={"githubTopic":topic,"queryUrl":query_url,"totalMatches":(result or {}).get("total_count",0),
          "returned":len(items),"accepted":accepted,"repositoryIds":[r["repositoryId"] for r in rows],
          "repositories":rows,"checkedAt":NOW}
        if category not in category_rows:
            category_rows[category]={"categoryId":"cat-"+category,"githubTopics":[],"queries":[],
              "totalMatches":0,"returned":0,"accepted":0,"repositoryIds":[],"repositories":[]}
        meta=category_rows[category]
        meta["githubTopics"].append(topic); meta["queries"].append(query_record)
        meta["totalMatches"]+=query_record["totalMatches"]; meta["returned"]+=len(items); meta["accepted"]+=accepted
        for row in rows:
            if row["repositoryId"] not in meta["repositoryIds"]:
                meta["repositoryIds"].append(row["repositoryId"]); meta["repositories"].append(row)
        meta["selectionSort"]="stars descending within each source topic query"
        meta["minimumStars"]=MIN_STARS; meta["checkedAt"]=NOW
        print(f"  accepted {accepted} of {len(items)} returned; {len(collected)} new unique details.",flush=True)
        time.sleep(7.0)

    # Add image fields to original seed records and category additions to taxonomy/category resources.
    for path in details_dir.glob("*.json"):
        try:
            obj=json.loads(path.read_text(encoding="utf-8")); data=obj.get("data",{})
            full=data.get("fullName")
            if not full: continue
            owner=data.get("owner",{})
            if "images" not in data:
                data["images"]={"ownerAvatarUrl":owner.get("avatarUrl"),
                  "repositoryPreviewUrl":f"https://opengraph.githubassets.com/1/{full}",
                  "repositoryPreviewType":"GitHub Open Graph generated image",
                  "ownerAvatarSource":"GitHub API owner.avatar_url or profile image endpoint","checkedAt":NOW}
            obj["generatedAt"]=NOW
            save_json(path,obj)
        except Exception: pass

    # Rebuild per-category lists using all main and additional category references.
    for category,meta in category_rows.items():
        path=API/"categories"/(category+".json")
        if path.exists():
            obj=json.loads(path.read_text(encoding="utf-8"))
            c=obj.get("data",{})
        else:
            c={"id":"cat-"+category,"name":category.replace("-"," ").title(),"slug":category,
              "description":"Developer repositories and libraries in this category.","iconName":"code",
              "displayColor":"#64748B","gradient":None,"parentId":None,"subcategoryIds":[],"repositoryIds":[],
              "repositoryCount":0,"displayOrder":99,"isVisible":True}
            obj=env(c)
        refs=[]
        for dpath in details_dir.glob("*.json"):
            try:
                dd=json.loads(dpath.read_text(encoding="utf-8")).get("data",{})
                if dd.get("categoryId")==("cat-"+category) or ("cat-"+category) in dd.get("additionalCategoryIds",[]):
                    refs.append({"repositoryId":dd["id"],"fullName":dd.get("fullName"),
                      "stars":(dd.get("githubStatistics") or {}).get("stars"),
                      "language":(dd.get("technicalSpecifications") or {}).get("primaryLanguage"),
                      "detailPath":"/api/v1/repositories/details/"+dpath.name})
            except Exception: pass
        refs.sort(key=lambda x:(x["stars"] or 0),reverse=True)
        c["repositoryIds"]=[x["repositoryId"] for x in refs]
        c["repositoryCount"]=len(refs)
        c["curatedCatalogue"]={"selectionMethod":"GitHub public Search API topic queries; stars descending within each query",
          "githubTopics":meta.get("githubTopics",[]),"minimumStars":MIN_STARS,"checkedAt":NOW,
          "editorialReview":"Required before describing this list as Git1-endorsed or Repo of the Day."}
        obj["data"]=c
        obj["generatedAt"]=NOW
        save_json(path,obj)

    # Taxonomies: retain existing items and include newly observed languages and topics.
    all_details=[]
    for path in details_dir.glob("*.json"):
        try: all_details.append(json.loads(path.read_text(encoding="utf-8"))["data"])
        except Exception: pass
    langs=sorted({d.get("technicalSpecifications",{}).get("primaryLanguage") for d in all_details if d.get("technicalSpecifications",{}).get("primaryLanguage")})
    language_rows=[{"id":"lang-"+slugify(x),"name":x,"slug":slugify(x),"iconName":"code","displayColor":"#64748B",
      "description":x+" repositories and libraries.","officialWebsite":None,"documentationUrl":None,"displayOrder":i,"isActive":True}
      for i,x in enumerate(langs,1)]
    save_json(API/"taxonomy"/"languages.json",env({"languages":language_rows,"totalLanguages":len(language_rows)}))

    save_json(API/"metadata"/"category-discovery.json",env({
      "source":"GitHub Search API","checkedAt":NOW,"minimumStars":MIN_STARS,"perCategoryLimit":PER_CATEGORY,
      "categories":category_rows,"errors":errors,"newUniqueRepositories":len(collected),
      "totalRepositoryDetailFiles":len(list(details_dir.glob("*.json"))),
      "important":"Popularity is a snapshot, not a quality guarantee. Category assignment is topic-query based and editorial review remains required."
    }))
    print("")
    print("CATEGORY CATALOGUE IMPORT COMPLETE")
    print("New unique repositories:",len(collected))
    print("Total detail files:",len(list(details_dir.glob("*.json"))))
    print("Categories queried:",len(category_rows))
    print("Errors:",len(errors))
    if errors: print(json.dumps(errors,indent=2))

if __name__=="__main__":
    main()
