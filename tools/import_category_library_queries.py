from pathlib import Path
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from collections import Counter, defaultdict
import argparse, importlib.util, json, os, re, time, urllib.parse, hashlib, sys

ROOT=Path(__file__).resolve().parents[1]
API=ROOT/"api"/"v1"
DETAILS=API/"repositories"/"details"
CACHE=ROOT/"research-source"/"category-library-expansion-search"
REPORT=ROOT/"research-source"/"category-library-expansion-report.json"
NOW=datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00","Z")
UA="Git1API-Category-Library-Expansion/2.0"
PER_PAGE=100
GAP=6.5
spec=importlib.util.spec_from_file_location("git1_category_importer",ROOT/"tools"/"import_category_repositories.py")
module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)

QUERIES=[
("ai-machine-learning","llm",100),("ai-machine-learning","ai-agents",100),("ai-machine-learning","deep-learning",100),
("android-development","android-library",25),("android-development","jetpack-compose",25),
("android-development","android-architecture",25),("android-development","kotlin-multiplatform",25),
("android-development","android-security",25),
("apis-integrations","api-client",100),("apis-integrations","graphql",100),
("automation-productivity","workflow-automation",100),
("backend-development","web-framework",100),("backend-development","api-framework",100),
("blockchain-web3","ethereum",100),("blockchain-web3","smart-contracts",100),
("cybersecurity","security-tools",100),("cybersecurity","application-security",100),
("data-science","data-science",100),("data-science","scientific-computing",100),
("databases-storage","database",100),("databases-storage","orm",100),
("developer-tools","developer-tools",100),("developer-tools","cli",100),
("devops-cloud","kubernetes",100),("devops-cloud","infrastructure-as-code",100),
("game-development","game-engine",100),("game-development","game-framework",100),
("learning-resources","awesome-list",100),
("networking-infrastructure","networking",100),("networking-infrastructure","network-library",100),
("open-source-applications","self-hosted",100),
("other","awesome",100),
("programming-languages","compiler",100),("programming-languages","language-server",100),
("testing-quality-assurance","testing",100),("testing-quality-assurance","test-automation",100),
("ui-ux-design-tools","design-system",100),("ui-ux-design-tools","component-library",100),
("web-development","frontend-framework",100),("web-development","javascript-library",100)
]

def load(p): return json.loads(p.read_text(encoding="utf-8-sig"))
def save(p,o):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def slugify(s): return re.sub(r"-+","-",re.sub(r"[^a-z0-9]+","-",str(s).lower().replace("/","-"))).strip("-")
def github_get(url):
    headers={"User-Agent":UA,"Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28"}
    token=os.environ.get("GITHUB_TOKEN")
    if token: headers["Authorization"]="Bearer "+token
    for attempt in range(4):
        try:
            req=Request(url,headers=headers)
            with urlopen(req,timeout=35) as r: return json.loads(r.read().decode("utf-8"))
        except HTTPError as e:
            if e.code==403 and attempt<3:
                reset=e.headers.get("X-RateLimit-Reset"); wait=65
                if reset:
                    try: wait=max(3,int(reset)-int(time.time())+2)
                    except Exception: pass
                print("Rate limit; retry wait",wait,"seconds",flush=True); time.sleep(wait)
            elif e.code in (429,500,502,503,504) and attempt<3:
                time.sleep(3*(attempt+1))
            else: raise
    raise RuntimeError("GitHub API retries exhausted")

def classify(item, category, topic):
    typ=module.classify_type(item)
    topics=[str(x).lower() for x in item.get("topics",[])]
    desc=(item.get("description") or "").lower()
    # Topic-scoped discovery is a signal, but descriptions and upstream topics still decide
    # whether it is a library, framework, command-line tool, resource or complete application.
    if "library" in topic or topic in ("api-client","graphql","network-library","javascript-library","component-library"):
        typ="library"
    elif "framework" in topic or topic in ("game-engine","game-framework","web-framework","api-framework","test-automation"):
        typ="framework"
    elif topic in ("security-tools","application-security","kubernetes","infrastructure-as-code","cli","compiler","language-server"):
        typ="cli-tool"
    elif topic=="awesome-list":
        typ="learning-resource"
    elif topic=="self-hosted":
        typ="application"
    elif topic=="ai-agents" and any(x in desc for x in ("framework","orchestration","agent framework")):
        typ="framework"
    elif typ=="application" and any(x in desc for x in ("a library for","library for","libraries for","sdk for","toolkit for","reusable component")):
        typ="library"
    elif typ=="application" and "framework" in desc:
        typ="framework"
    if category=="learning-resources" and typ=="application": typ="learning-resource"
    if category=="open-source-applications": typ="application"
    return typ

def excluded(item):
    text=" ".join([item.get("name") or "",item.get("description") or ""," ".join(item.get("topics") or [])]).lower()
    return any(x in text for x in ["hentai","porn","adult-content","stealer","keylogger","ransomware","botnet"])

def get_existing():
    found={}
    for p in DETAILS.glob("*.json"):
        try:
            d=load(p).get("data",{})
            if d.get("fullName"): found[d["fullName"].lower()]=p
        except Exception: pass
    return found

def add_membership(data,category,topic,url):
    cid="cat-"+category
    if data.get("categoryId")!=cid:
        extras=data.setdefault("additionalCategoryIds",[])
        if cid not in extras: extras.append(cid)
    data.setdefault("subcategoryIds",[])
    sources=data.setdefault("libraryDiscoverySources",[])
    if not any(x.get("queryUrl")==url for x in sources):
        sources.append({"source":"GitHub public Search API category library discovery",
          "githubTopic":topic,"queryUrl":url,"checkedAt":NOW})
    tags=data.setdefault("tags",[])
    for t in ["library-catalogue",category]:
        if t not in tags: tags.append(t)

def main():
    parser=argparse.ArgumentParser(description="Refresh category-specific library/framework/tool discovery data.")
    parser.add_argument("--refresh",action="store_true",help="Ignore saved query responses and fetch fresh GitHub Search API results.")
    args=parser.parse_args()
    CACHE.mkdir(parents=True,exist_ok=True)
    existing=get_existing()
    queries=[]; errors=[]; newly=Counter(); linked=Counter(); accepted_counts=Counter()
    for i,(category,topic,minstars) in enumerate(QUERIES,1):
        q=f"topic:{topic} stars:>{minstars} fork:false archived:false"
        url="https://api.github.com/search/repositories?"+urllib.parse.urlencode({"q":q,"sort":"stars","order":"desc","per_page":PER_PAGE})
        cache=CACHE/(category+"__"+topic+".json")
        cached=cache.exists() and not args.refresh
        if cached:
            result=load(cache)
        else:
            print(f"[{i}/{len(QUERIES)}] topic:{topic} -> {category}",flush=True)
            try:
                result=github_get(url)
                save(cache,result)
            except Exception as e:
                errors.append({"category":category,"topic":topic,"error":str(e)})
                queries.append({"category":category,"topic":topic,"queryUrl":url,"error":str(e)})
                time.sleep(GAP)
                continue
        rows=[]; count_new=0; count_linked=0
        for item in result.get("items",[]):
            full=(item.get("full_name") or "").strip()
            if not full or "/" not in full or item.get("fork") or item.get("archived") or excluded(item):
                continue
            typ=classify(item,category,topic)
            # Keep every useful type in the right taxonomy; the type remains explicit for app filtering.
            if typ not in ("library","framework","cli-tool","application","learning-resource"):
                continue
            key=full.lower()
            if key in existing:
                path=existing[key]; obj=load(path); data=obj["data"]
                add_membership(data,category,topic,url)

                # Refresh the live GitHub snapshot for every existing repository returned
                # by this query; preserve the editorial/documentation fields.
                stats=data.setdefault("githubStatistics",{})
                stats.update({
                    "stars":item.get("stargazers_count"),
                    "forks":item.get("forks_count"),
                    "watchers":item.get("watchers_count"),
                    "openIssuesAndPullRequests":item.get("open_issues_count"),
                    "lastPushAt":item.get("pushed_at"),
                    "createdAt":item.get("created_at"),
                    "updatedAt":item.get("updated_at"),
                    "source":"GitHub Search API refreshed category snapshot",
                    "sourceUrl":url,
                    "checkedAt":NOW
                })
                tech=data.setdefault("technicalSpecifications",{})
                tech.update({
                    "primaryLanguage":item.get("language"),
                    "defaultBranch":item.get("default_branch") or tech.get("defaultBranch"),
                    "visibility":item.get("visibility"),
                    "archived":bool(item.get("archived")),
                    "fork":bool(item.get("fork")),
                    "topics":item.get("topics") or []
                })
                licence=item.get("license") or {}
                data.setdefault("license",{}).update({
                    "name":licence.get("name"),
                    "spdxId":licence.get("spdx_id"),
                    "url":licence.get("url"),
                    "verifiedAt":NOW if licence else None
                })
                owner=data.setdefault("owner",{})
                owner["name"]=(item.get("owner") or {}).get("login") or owner.get("name")
                owner["avatarUrl"]=(item.get("owner") or {}).get("avatar_url") or owner.get("avatarUrl")
                if item.get("description"):
                    data["shortDescription"]=item["description"]
                    data["fullDescription"]=item["description"]
                maintenance=data.setdefault("maintenance",{})
                maintenance.update({
                    "status":module.maintenance_status(item),
                    "lastPushAt":item.get("pushed_at"),
                    "archived":bool(item.get("archived")),
                    "lastVerifiedAt":NOW,
                    "openIssuesAndPullRequests":item.get("open_issues_count")
                })
                data["dataVerificationDate"]=NOW
                existing_tags=data.setdefault("tags",[])
                for tag in item.get("topics",[]):
                    if tag not in existing_tags: existing_tags.append(tag)
                if data.get("repositoryType")=="application" and typ in ("library","framework","cli-tool"):
                    data["repositoryType"]=typ
                    data.setdefault("repositoryClassification",{}).update({
                      "type":typ,"source":"GitHub topic-based library discovery",
                      "sourceUrl":url,"reviewStatus":"discovery heuristic"})
                obj["generatedAt"]=NOW; save(path,obj); count_linked+=1
            else:
                obj=module.build_detail(item,category,topic,url)
                data=obj["data"]; data["repositoryType"]=typ
                data.setdefault("repositoryClassification",{}).update({
                  "type":typ,"source":"GitHub Search API category topic discovery",
                  "sourceUrl":url,"reviewStatus":"discovery heuristic; not individually editorial-reviewed"})
                add_membership(data,category,topic,url)
                if typ in ("library","framework"):
                    data["editorial"]["categorySelectionReason"]="Added from a category-specific GitHub topic search focused on libraries or frameworks, sorted by stars. Check upstream README, release history, compatibility and license before production use."
                path=DETAILS/(data["slug"]+".json")
                if path.exists():
                    path=DETAILS/(data["slug"]+"-"+hashlib.sha1(key.encode()).hexdigest()[:8]+".json")
                save(path,obj); existing[key]=path; count_new+=1
            rows.append({"fullName":full,"repositoryType":typ,"stars":item.get("stargazers_count"),
              "language":item.get("language"),"detailPath":"/api/v1/repositories/details/"+existing[key].name})
        newly[category]+=count_new; linked[category]+=count_linked; accepted_counts[category]+=len(rows)
        queries.append({"category":category,"topic":topic,"minimumStars":minstars,"queryUrl":url,
          "totalMatches":result.get("total_count",0),"returned":len(result.get("items",[])),
          "accepted":len(rows),"newRepositoryDetailsAdded":count_new,"existingRecordsLinked":count_linked,
          "loadedFromCache":cached,"repositoryTypes":dict(Counter(x["repositoryType"] for x in rows)),
          "repositories":rows,"checkedAt":NOW})
        print(f"  accepted={len(rows)} new={count_new} linked={count_linked} cache={cached}",flush=True)
        if not cached: time.sleep(GAP)
    report={"generatedAt":NOW,"source":"GitHub public Search API",
      "queryCount":len(QUERIES),"queryResults":queries,"errors":errors,
      "newRepositoryDetailsByCategory":dict(newly),"existingRepositoryLinksByCategory":dict(linked),
      "acceptedTopicRowsByCategory":dict(accepted_counts),
      "totalNewRepositoryDetails":sum(newly.values()),"totalExistingLinks":sum(linked.values()),
      "minimumStars":"Android-specific topics >25; other topics >100; one page of up to 100 per topic query.",
      "classification":"Repository type and category assignment are discovery metadata based on GitHub topic and repository text. They are not endorsements or independent compatibility/security reviews."}
    save(ROOT/"research-source"/"category-library-search-import-report.json",report)
    print("CATEGORY_TOPIC_LIBRARY_IMPORT_COMPLETE",flush=True)
    print("New records",sum(newly.values()),"Existing links",sum(linked.values()),"Errors",len(errors),flush=True)
    print("By category",dict(newly),flush=True)

if __name__=="__main__": main()
