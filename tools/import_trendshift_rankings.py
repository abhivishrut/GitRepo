from __future__ import annotations
import calendar, hashlib, json, re
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
API=ROOT/"api"/"v1"
RAW=ROOT/"research-source"/"trendshift"
OUT=API/"trendshift-rankings"
STAMP=datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00","Z")
TODAY=datetime.now(timezone.utc).date()
PAGE_SIZE=250
LANGUAGES=[("all","All languages"),("c","C"),("csharp","C#"),("cpp","C++"),("dart","Dart"),("go","Go"),("java","Java"),("javascript","JavaScript"),("kotlin","Kotlin"),("php","PHP"),("python","Python"),("ruby","Ruby"),("rust","Rust"),("swift","Swift"),("typescript","TypeScript"),("zig","Zig")]
LANG_LABELS=dict(LANGUAGES)
SOURCE_FILTERS={"all":"all","all languages":"all","c":"c","c#":"csharp","c++":"cpp","dart":"dart","go":"go","java":"java","javascript":"javascript","kotlin":"kotlin","php":"php","python":"python","ruby":"ruby","rust":"rust","swift":"swift","typescript":"typescript","zig":"zig"}
TIMEFRAMES=["daily","weekly","monthly","yearly"]
TF_LABELS={"daily":"Repo of the Day","weekly":"Repo of the Week","monthly":"Repo of the Month","yearly":"Repo of the Year"}
AI_RE=re.compile(r"\b(ai|artificial intelligence|machine learning|deep learning|llm|llms|large language model|generative ai|genai|nlp|natural language processing|computer vision|neural network|transformer|diffusion|rag|retrieval augmented generation|agentic|ai agent|mlops|pytorch|tensorflow|scikit learn|hugging face|huggingface|embedding|vector database)\b",re.I)

def env(data,metadata=None):
    return {"apiVersion":"1.0.0","success":True,"generatedAt":STAMP,"data":data,"pagination":None,"metadata":metadata or {}}
def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))
def write(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def slugify(s):
    s=re.sub(r"[^a-z0-9]+","-",s.lower().replace("/","-"))
    return re.sub(r"-+","-",s).strip("-") or "repository"
def pstart(tf,key):
    if tf=="daily": return date.fromisoformat(key)
    if tf=="weekly": return datetime.strptime(key+"-1","%G-W%V-%u").date()
    if tf=="monthly":
        y,m=key.split("-M"); return date(int(y),int(m),1)
    return date(int(key),1,1)
def pend(tf,key):
    s=pstart(tf,key)
    if tf=="daily": return s
    if tf=="weekly": return s+timedelta(days=6)
    if tf=="monthly": return date(s.year,s.month,calendar.monthrange(s.year,s.month)[1])
    return date(s.year,12,31)

def main():
    if not (RAW/"index.json").exists(): raise SystemExit("Missing research-source/trendshift/index.json")
    groups={tf:defaultdict(lambda:defaultdict(list)) for tf in TIMEFRAMES}
    repos={}
    raw_count=0
    source_row_count=0
    tombstone_count=0
    for tf in TIMEFRAMES:
        for lang,label in LANGUAGES:
            source=RAW/tf/f"{tf}-{lang}.json"
            if not source.exists(): raise SystemExit(f"Missing source file: {source}")
            rows=read(source); raw_count+=1
            for x in rows:
                source_row_count+=1
                raw_full=str(x.get("full_name","")).strip()
                valid_repo=("/" in raw_full and bool(raw_full.partition("/")[0]) and bool(raw_full.partition("/")[2]) and not raw_full.lower().startswith("renamed-away:"))
                raw_filter=str(x.get("language_filter") or lang).strip().lower()
                normalized_filter=SOURCE_FILTERS.get(raw_filter,lang)
                row={"timeframe":tf,"periodKey":x["period_key"],"languageFilter":normalized_filter,
                     "rank":x.get("rank"),"score":x.get("score"),"fullName":raw_full if valid_repo else None,
                     "sourceFullName":raw_full,"recordStatus":"repository" if valid_repo else "repository-renamed-or-unavailable",
                     "description":x.get("description"),"language":x.get("language"),"githubUrl":x.get("github_url"),
                     "createdAt":x.get("created_at"),"starsTotal":x.get("stars_total"),"starsGained":x.get("stars_gained"),
                     "forksTotal":x.get("forks_total"),"forksGained":x.get("forks_gained"),"tags":x.get("tags") or [],
                     "socialMentionPlatforms":x.get("social_mention_platforms") or []}
                groups[tf][row["periodKey"]][row["languageFilter"]].append(row)
                if not valid_repo:
                    tombstone_count+=1
                    continue
                key=raw_full.lower()
                repos.setdefault(key,{"fullName":raw_full,"rows":[]})["rows"].append(row)

    # Stable unique slugs.
    slugs={}; used=set()
    for key,b in sorted(repos.items()):
        base=slugify(b["fullName"])
        slug=base
        if slug in used: slug=base+"-"+hashlib.sha1(key.encode()).hexdigest()[:8]
        used.add(slug); slugs[key]=slug

    # Build individual period snapshots and period indexes.
    tf_indexes={}; period_files=0
    for tf in TIMEFRAMES:
        pkeys=sorted(groups[tf],key=lambda k:pstart(tf,k))
        index_periods=[]
        for key in pkeys:
            rankings=[]; total=0
            for lang,label in LANGUAGES:
                items=sorted(groups[tf][key].get(lang,[]),key=lambda r:(r.get("rank") or 999999,(r.get("fullName") or r.get("sourceFullName") or "").lower()))
                if not items: continue
                out_items=[]
                for r in items:
                    common={"rank":r["rank"],"score":r["score"],"description":r["description"],"language":r["language"],
                      "sourceRepositoryUrl":r["githubUrl"],"createdAt":r["createdAt"],"starsTotal":r["starsTotal"],
                      "starsGained":r["starsGained"],"forksTotal":r["forksTotal"],"forksGained":r["forksGained"],
                      "tags":r["tags"],"socialMentionPlatforms":r["socialMentionPlatforms"]}
                    if r["recordStatus"]=="repository":
                        owner=r["fullName"].partition("/")[0]
                        out_items.append({**common,"recordStatus":"repository","repositoryId":"trendshift-repo-"+slugs[r["fullName"].lower()],
                          "fullName":r["fullName"],"githubUrl":r["githubUrl"],
                          "images":{"ownerAvatarUrl":f"https://github.com/{owner}.png?size=128","repositoryPreviewUrl":f"https://opengraph.githubassets.com/1/{r['fullName']}"}})
                    else:
                        out_items.append({**common,"recordStatus":"repository-renamed-or-unavailable","repositoryId":None,
                          "fullName":None,"sourceFullName":r["sourceFullName"],"githubUrl":None})
                total+=len(out_items)
                rankings.append({"languageFilter":lang,"languageLabel":label,"repositoryCount":len(out_items),"repositories":out_items})
            start=pstart(tf,key); end=pend(tf,key); partial=start<=TODAY<=end
            path=f"/api/v1/trendshift-rankings/{tf}/{key}.json"
            write(OUT/tf/f"{key}.json",env({"timeframe":tf,"timeframeLabel":TF_LABELS[tf],"periodKey":key,
              "periodStart":start.isoformat(),"periodEnd":end.isoformat(),"isPartialPeriod":partial,"timezone":"UTC",
              "source":"Trendshift third-party ranking archive","rankingFilters":rankings,"totalRankingEntries":total,
              "availableLanguageFilters":[r["languageFilter"] for r in rankings]},
              {"isThirdPartyData":True,"notOfficialGitHubAwards":True,"sourceRepository":"https://github.com/quantavil/trendshift"}))
            period_files+=1
            index_periods.append({"periodKey":key,"periodStart":start.isoformat(),"periodEnd":end.isoformat(),
              "isPartialPeriod":partial,"rankingEntryCount":total,"languageFilterCount":len(rankings),
              "languageFilters":[r["languageFilter"] for r in rankings],"path":path})
        starts=[x["periodStart"] for x in index_periods]; ends=[x["periodEnd"] for x in index_periods]
        tf_data={"timeframe":tf,"timeframeLabel":TF_LABELS[tf],"timezone":"UTC","periodCount":len(index_periods),
          "totalRankingEntries":sum(x["rankingEntryCount"] for x in index_periods),"coverageStart":min(starts) if starts else None,
          "coverageEnd":max(ends) if ends else None,
          "availableLanguageFilters":[{"id":k,"label":v} for k,v in LANGUAGES if any(k in p["languageFilters"] for p in index_periods)],
          "periods":list(reversed(index_periods))}
        write(OUT/tf/"index.json",env(tf_data,{"isThirdPartyData":True,"sourceRepository":"https://github.com/quantavil/trendshift"}))
        tf_indexes[tf]=tf_data

    # One profile per unique repository, preserving every rank appearance.
    profiles=[]; ai_profiles=[]; profile_path_by_name={}
    for key,b in repos.items():
        full=b["fullName"]; slug=slugs[key]; rows=b["rows"]
        ordered=sorted(rows,key=lambda r:(pstart(r["timeframe"],r["periodKey"]),r["timeframe"],r["languageFilter"]))
        first=ordered[0]; latest=ordered[-1]
        owner,_,name=full.partition("/")
        tags=sorted({str(t) for r in rows for t in r["tags"]},key=str.lower)
        timeframes=sorted({r["timeframe"] for r in rows},key=TIMEFRAMES.index)
        latest_snapshot={"periodKey":latest["periodKey"],"timeframe":latest["timeframe"],"languageFilter":latest["languageFilter"],
          "starsTotal":latest["starsTotal"],"starsGained":latest["starsGained"],"forksTotal":latest["forksTotal"],
          "forksGained":latest["forksGained"],"score":latest["score"]}
        detail_path=f"/api/v1/trendshift-rankings/repositories/details/{slug}.json"
        profile_path_by_name[key]=detail_path
        appearances=[{"timeframe":r["timeframe"],"timeframeLabel":TF_LABELS[r["timeframe"]],"periodKey":r["periodKey"],
          "languageFilter":r["languageFilter"],"languageLabel":LANG_LABELS.get(r["languageFilter"],r["languageFilter"]),
          "rank":r["rank"],"score":r["score"],"starsTotal":r["starsTotal"],"starsGained":r["starsGained"],
          "forksTotal":r["forksTotal"],"forksGained":r["forksGained"],
          "periodPath":f"/api/v1/trendshift-rankings/{r['timeframe']}/{r['periodKey']}.json"}
          for r in sorted(rows,key=lambda r:(pstart(r["timeframe"],r["periodKey"]),r["timeframe"],r["languageFilter"]),reverse=True)]
        best=min((r["rank"] for r in rows if isinstance(r.get("rank"),int)),default=None)
        profile={"repositoryId":"trendshift-repo-"+slug,"slug":slug,"name":name,"owner":owner,"fullName":full,
          "repositoryUrl":"https://github.com/"+full,"shortDescription":latest["description"],"primaryLanguage":latest["language"],
          "createdAt":latest["createdAt"],"tags":tags,
          "images":{"ownerAvatarUrl":f"https://github.com/{owner}.png?size=128",
                    "repositoryPreviewUrl":f"https://opengraph.githubassets.com/1/{full}",
                    "repositoryPreviewType":"GitHub Open Graph generated image"},
          "latestAvailableSnapshot":latest_snapshot,"rankingAppearances":len(appearances),"rankedTimeframes":timeframes,
          "firstRankingAppearance":{"timeframe":first["timeframe"],"periodKey":first["periodKey"],"languageFilter":first["languageFilter"],"rank":first["rank"]},
          "bestRankObserved":best,"detailPath":detail_path}
        profiles.append(profile)
        searchable=" ".join([full,latest["description"] or ""," ".join(tags)])
        terms=sorted({m.group(0).lower() for m in AI_RE.finditer(searchable)})
        if terms:
            ai=dict(profile)
            ai["aiMlDiscovery"]={"matchedTerms":terms,"classificationMethod":"keyword match against repository name, description and source tags","editorialReview":"not individually reviewed"}
            ai_profiles.append(ai)
        detail={"repositoryId":profile["repositoryId"],"slug":slug,"name":name,
          "owner":{"login":owner,"avatarUrl":profile["images"]["ownerAvatarUrl"]},"fullName":full,
          "repositoryUrl":profile["repositoryUrl"],"shortDescription":profile["shortDescription"],
          "primaryLanguage":profile["primaryLanguage"],"createdAt":profile["createdAt"],"tags":tags,
          "socialMentionPlatforms":sorted({s for r in rows for s in r["socialMentionPlatforms"]}),
          "images":profile["images"],"latestAvailableSnapshot":latest_snapshot,
          "rankingSummary":{"totalAppearances":len(appearances),"timeframes":timeframes,"bestRankObserved":best,
            "firstAppearance":profile["firstRankingAppearance"]},
          "rankingAppearances":appearances,
          "source":{"platform":"Trendshift","sourceRepository":"https://github.com/quantavil/trendshift",
            "sourceStaticApi":"https://quantavil.github.io/trendshift/data/","sourceDataSnapshot":"2026-12-16",
            "isOfficialGitHubAward":False,
            "dataLicense":"Source mirror declares AGPL-3.0; separate rights for upstream ranking data are not specified."},
          "editorialNote":"Third-party Trendshift ranking, not a GitHub endorsement or a Git1 editorial award. Rank scope depends on timeframe and language filter."}
        write(OUT/"repositories"/"details"/f"{slug}.json",env(detail,{"isThirdPartyData":True,"sourceRepository":"https://github.com/quantavil/trendshift"}))

    def sort_profile(p):
        s=p["latestAvailableSnapshot"]
        return (pstart(s["timeframe"],s["periodKey"]),s.get("starsTotal") or 0,p["fullName"].lower())
    profiles.sort(key=sort_profile,reverse=True); ai_profiles.sort(key=sort_profile,reverse=True)

    def write_pages(records,folder,route):
        pages=[]
        for offset in range(0,len(records),PAGE_SIZE):
            n=offset//PAGE_SIZE+1; chunk=records[offset:offset+PAGE_SIZE]
            next_path=f"{route}/pages/page-{n+1:03d}.json" if offset+PAGE_SIZE<len(records) else None
            prev_path=f"{route}/pages/page-{n-1:03d}.json" if n>1 else None
            write(folder/f"page-{n:03d}.json",env({"repositories":chunk,"currentPage":n,"pageSize":PAGE_SIZE,
              "totalRecords":len(records),"totalPages":(len(records)+PAGE_SIZE-1)//PAGE_SIZE,
              "hasNextPage":next_path is not None,"hasPreviousPage":n>1,"nextPagePath":next_path,"previousPagePath":prev_path}))
            pages.append({"page":n,"path":f"{route}/pages/page-{n:03d}.json","recordCount":len(chunk)})
        return pages
    repo_route="/api/v1/trendshift-rankings/repositories"
    repo_pages=write_pages(profiles,OUT/"repositories"/"pages",repo_route)
    write(OUT/"repositories"/"index.json",env({"totalRepositories":len(profiles),"pageSize":PAGE_SIZE,"totalPages":len(repo_pages),
      "pages":repo_pages,"detailPattern":repo_route+"/details/{slug}.json",
      "sort":"latest available ranking period descending, then stars snapshot descending"},
      {"isThirdPartyData":True,"sourceRepository":"https://github.com/quantavil/trendshift"}))
    ai_route="/api/v1/trendshift-rankings/ai-machine-learning"
    ai_pages=write_pages(ai_profiles,OUT/"ai-machine-learning"/"pages",ai_route)
    write(OUT/"ai-machine-learning"/"index.json",env({"name":"AI & Machine Learning",
      "description":"Trendshift-ranked repositories matching AI/ML discovery keywords.","candidateCount":len(ai_profiles),
      "pageSize":PAGE_SIZE,"totalPages":len(ai_pages),"pages":ai_pages,
      "classification":{"method":"Keyword matching against repository name, description and source tags.",
        "editorialReview":"Not individually reviewed; false positives and missed projects are possible."},
      "repositoryDetailPattern":repo_route+"/details/{slug}.json"},
      {"isThirdPartyData":True,"sourceRepository":"https://github.com/quantavil/trendshift"}))

    # Main archive index.
    coverage={tf:{"timeframeLabel":tf_indexes[tf]["timeframeLabel"],"periodCount":tf_indexes[tf]["periodCount"],
      "totalRankingEntries":tf_indexes[tf]["totalRankingEntries"],"coverageStart":tf_indexes[tf]["coverageStart"],
      "coverageEnd":tf_indexes[tf]["coverageEnd"],"indexPath":f"/api/v1/trendshift-rankings/{tf}/index.json"} for tf in TIMEFRAMES}
    valid_appearances=sum(len(b["rows"]) for b in repos.values())
    total_rows=source_row_count
    write(OUT/"index.json",env({"name":"Trendshift Repository Rankings Archive",
      "description":"Third-party historical daily, weekly, monthly and yearly repository rankings.",
      "source":{"name":"Trendshift","website":"https://trendshift.io/","archiveRepository":"https://github.com/quantavil/trendshift",
        "staticDataBaseUrl":"https://quantavil.github.io/trendshift/data/","capturedAt":"2026-12-16",
        "isOfficialGitHubData":False,"isGit1EditorialContent":False,"sourceRepositoryLicense":"AGPL-3.0",
        "rankingDataLicense":"Not separately identified; review Trendshift terms before commercial redistribution."},
      "coverage":coverage,"languageFilters":[{"id":k,"label":v} for k,v in LANGUAGES],
      "summary":{"uniqueRepositories":len(profiles),"rankingEntriesAcrossAllTimeframesAndFilters":total_rows,
        "validRepositoryAppearances":valid_appearances,"unresolvedRenamedRepositoryEntries":tombstone_count,
        "periodFiles":period_files,"sourceFilesImported":raw_count,"aiMachineLearningKeywordCandidates":len(ai_profiles),
        "repositoryCatalogueIndexPath":repo_route+"/index.json","aiMachineLearningIndexPath":ai_route+"/index.json"},
      "methodology":{"listSize":"Up to 25 repositories per period and language filter.",
        "filters":"All languages plus 15 language-specific rankings.","rankingScore":"Source-provided Trendshift score; not recalculated by Git1.",
        "duplicates":"Period files preserve each appearance; repository profiles deduplicate by owner/repository name."},
      "limitations":["Daily mirror coverage is only 2026-11-11 through 2026-12-15.",
        "Weekly coverage begins 2024-W01; monthly coverage begins 2024-M01; yearly coverage begins 2024.",
        "2026 weekly, monthly and yearly periods are partial as captured on 2026-12-16.",
        "This is an independent Trendshift ranking archive, not a GitHub-official awards programme.",
        "Metrics are source snapshots, not live GitHub values.",
        "Full README, install guides, source files, issues, discussions and wikis are not included for every repo."]},
      {"isThirdPartyData":True,"generatedAt":STAMP}))

    # Enrich intersecting entries in the existing Git1 catalogue without merging ranking records into editorial categories.
    existing={}
    for p in (API/"repositories"/"details").glob("*.json"):
        o=read(p); fn=o.get("data",{}).get("fullName")
        if fn: existing[fn.lower()]=p
    enriched=0
    for key,p in existing.items():
        if key not in repos: continue
        o=read(p); d=o.setdefault("data",{})
        d["trendshiftRankingProfilePath"]=profile_path_by_name[key]
        d["trendshiftRankingAppearances"]=len(repos[key]["rows"])
        d["trendshiftRankedTimeframes"]=sorted({x["timeframe"] for x in repos[key]["rows"]},key=TIMEFRAMES.index)
        write(p,o); enriched+=1

    # Update global search; keep the editorial catalogue and third-party archive as distinct entity types.
    search_path=API/"search"/"global-index.json"
    if search_path.exists():
        o=read(search_path); items=o.setdefault("data",{}).setdefault("items",[])
        by_name={str(x.get("fullName","")).lower():x for x in items
          if x.get("entityType") in ("repository","trendshift-repository") and x.get("fullName")}
        for p in profiles:
            key=p["fullName"].lower()
            if key in by_name:
                it=by_name[key]; it["trendshiftRankingProfilePath"]=p["detailPath"]
                it["trendshiftRankingAppearances"]=p["rankingAppearances"]; it["trendshiftRankedTimeframes"]=p["rankedTimeframes"]
            else:
                it={"entityType":"trendshift-repository","id":p["repositoryId"],"slug":p["slug"],"name":p["name"],
                  "fullName":p["fullName"],"description":p["shortDescription"],"categoryIds":[],
                  "language":p["primaryLanguage"],"tags":p["tags"],
                  "searchText":" ".join([p["name"],p["fullName"],p["shortDescription"] or "",
                    p["primaryLanguage"] or ""," ".join(p["tags"]),"repo of the day repo of the week repo of the month repo of the year trendshift"]).lower(),
                  "detailPath":p["detailPath"],"trendshiftRankingProfilePath":p["detailPath"],
                  "trendshiftRankingAppearances":p["rankingAppearances"],"trendshiftRankedTimeframes":p["rankedTimeframes"]}
                items.append(it); by_name[key]=it
        o["data"]["totalRecords"]=len(items); o["generatedAt"]=STAMP
        o.setdefault("metadata",{})["trendshiftRankedRepositories"]=len(profiles)
        write(search_path,o)

    # Add app discoverability routes.
    config_path=API/"app"/"config.json"
    if config_path.exists():
        o=read(config_path); d=o["data"]; flags=d.setdefault("featureFlags",{})
        flags["trendshiftRankingsArchive"]=True; flags["trendshiftAiMachineLearningCollection"]=True
        d.setdefault("dataSources",{})["trendshiftRankings"]="Third-party Trendshift daily/weekly/monthly/yearly rankings mirrored by quantavil/trendshift; not GitHub-official or Git1 editorial awards."
        write(config_path,o)
    home_path=API/"app"/"home.json"
    if home_path.exists():
        o=read(home_path); d=o["data"]; sections=d.setdefault("sections",[])
        sections=[x for x in sections if x.get("id") not in ("trendshift-rankings","trendshift-ai-machine-learning")]
        sections += [
          {"id":"trendshift-rankings","title":"Repo of the Day / Week / Month / Year",
           "description":"Browse Trendshift third-party rankings across four timeframes and 15 language filters.",
           "visible":True,"archiveIndexPath":"/api/v1/trendshift-rankings/index.json","isThirdPartyHistoricalData":True},
          {"id":"trendshift-ai-machine-learning","title":"AI & Machine Learning Ranked Repositories",
           "description":"AI/ML keyword-discovery candidates among Trendshift-ranked repositories.",
           "visible":True,"collectionPath":"/api/v1/trendshift-rankings/ai-machine-learning/index.json","isKeywordClassified":True}]
        d["sections"]=sections; write(home_path,o)
    nav_path=API/"app"/"navigation.json"
    if nav_path.exists():
        o=read(nav_path); items=o["data"].setdefault("items",[])
        archive=next((x for x in items if x.get("id")=="archive"),None)
        if archive is not None:
            subs=[x for x in archive.setdefault("subsections",[]) if x.get("id")!="trendshift-rankings"]
            subs.append({"id":"trendshift-rankings","title":"Repo of the Day / Week / Month / Year","path":"/api/v1/trendshift-rankings/index.json"})
            archive["subsections"]=subs
        if not any(x.get("id")=="trendshift-ai-machine-learning" for x in items):
            items.append({"id":"trendshift-ai-machine-learning","title":"AI & ML Repos","icon":"brain-circuit",
              "path":"/api/v1/trendshift-rankings/ai-machine-learning/index.json","order":max((x.get("order",0) for x in items),default=0)+1})
        write(nav_path,o)
    api_info=API/"metadata"/"api-info.json"
    if api_info.exists():
        o=read(api_info); groups=o["data"].setdefault("resourceGroups",[])
        if "trendshift-rankings" not in groups: groups.append("trendshift-rankings")
        o["data"]["trendshiftRankingsBasePath"]="/api/v1/trendshift-rankings/"; write(api_info,o)
    stats_path=API/"metadata"/"data-statistics.json"
    if stats_path.exists():
        o=read(stats_path); d=o["data"]
        d.update({"trendshiftRankedRepositories":len(profiles),"trendshiftRankingEntries":total_rows,
          "trendshiftRankingPeriodFiles":period_files,"trendshiftDailyPeriodCount":tf_indexes["daily"]["periodCount"],
          "trendshiftWeeklyPeriodCount":tf_indexes["weekly"]["periodCount"],"trendshiftMonthlyPeriodCount":tf_indexes["monthly"]["periodCount"],
          "trendshiftYearlyPeriodCount":tf_indexes["yearly"]["periodCount"],"trendshiftAiMachineLearningCandidates":len(ai_profiles),
          "trendshiftUnresolvedEntries":tombstone_count,"trendshiftSourceFilesImported":raw_count,
          "trendshiftExistingCatalogueOverlap":enriched})
        write(stats_path,o)

    coverage_doc="\n".join([f"| {tf.title()} | {tf_indexes[tf]['coverageStart']} to {tf_indexes[tf]['coverageEnd']} | {tf_indexes[tf]['periodCount']} | {tf_indexes[tf]['totalRankingEntries']:,} |" for tf in TIMEFRAMES])
    doc=f"""# Trendshift Rankings Archive

## What this archive contains

This is an archive of Trendshift's third-party Repository of the Day, Week, Month and Year rankings. It is not a GitHub-official awards programme and not Git1's editorial selection.

Source archive: https://github.com/quantavil/trendshift  
Static JSON mirror: https://quantavil.github.io/trendshift/data/  
Trendshift website: https://trendshift.io/

## Verified coverage

| Ranking | Period coverage | Periods | Ranking entries across 16 filters |
|---|---:|---:|---:|
{coverage_doc}

The 16 filters are All languages plus C, C#, C++, Dart, Go, Java, JavaScript, Kotlin, PHP, Python, Ruby, Rust, Swift, TypeScript and Zig. Each list contains up to 25 ranked repositories.

## Imported counts

- Unique repositories (deduplicated by owner/repository): **{len(profiles):,}**
- Ranking appearances across dates, timeframes and language filters: **{total_rows:,}**
- Period snapshot files: **{period_files:,}**
- Source ranking files imported: **{raw_count}**
- AI/ML keyword-discovery candidates: **{len(ai_profiles):,}**
- Ranking rows whose repositories were renamed/deleted and no longer have an owner/repo slug: **{tombstone_count:,}** (preserved in period snapshots, without fabricated repository profiles)
- Existing Git1 catalogue repositories enriched with ranking profile links: **{enriched:,}**

One repository can appear in many time periods and in both the overall and language-specific rankings. Period snapshots preserve every appearance; repository profiles consolidate them.

## API endpoints

- api/v1/trendshift-rankings/index.json â€” source, coverage and counts.
- api/v1/trendshift-rankings/daily/index.json â€” daily period index.
- api/v1/trendshift-rankings/weekly/index.json â€” weekly period index.
- api/v1/trendshift-rankings/monthly/index.json â€” monthly period index.
- api/v1/trendshift-rankings/yearly/index.json â€” yearly period index.
- api/v1/trendshift-rankings/{{timeframe}}/{{period-key}}.json â€” one period with available language rankings.
- api/v1/trendshift-rankings/repositories/index.json â€” unique repository catalogue.
- api/v1/trendshift-rankings/repositories/pages/page-NNN.json â€” repository summary pages.
- api/v1/trendshift-rankings/repositories/details/{{slug}}.json â€” repository profile and all ranking appearances.
- api/v1/trendshift-rankings/ai-machine-learning/index.json â€” AI/ML discovery collection.

## Coverage limitations

- Daily archive only covers 11 November 2026 through 15 December 2026; it is not a full daily archive back to 2024.
- Weekly starts at 2024-W01; monthly starts at 2024-M01; yearly starts in 2024.
- The 2026 weekly, monthly and yearly periods are partial in this capture dated 16 December 2026.
- The previous historical-trending dataset remains separate. It represents third-party GitHub Trending snapshots and must not be relabelled as Repo of the Day/Week/Month/Year rankings.
- Ranking records provide source descriptions, language, tags, score, star/fork snapshots and social mention platforms. Full README, install instructions and all source files are not included for every repository.
- Stars and forks are historical snapshots, not live values. Git1 does not recalculate Trendshift scores.

## AI and Machine Learning

The AI/ML collection is keyword-based discovery across repository names, descriptions and source tags. Candidates are not individually reviewed, so false positives and missed projects are possible. This is separate from the existing Git1 curated AI & Machine Learning category.

## Attribution and licensing caution

The source repository declares AGPL-3.0. That should not automatically be treated as a blanket licence for third-party GitHub names, descriptions, logos, ranking data or Trendshift marks. Trendshift's paid Signal API terms state raw API data is non-redistributable; Git1 imported files from the public static mirror, not from a paid Signal API endpoint. Review the source repository and Trendshift terms before commercial redistribution.

- Source repository: https://github.com/quantavil/trendshift
- Source license: https://github.com/quantavil/trendshift/blob/main/LICENSE
- Trendshift Signal terms: https://trendshift.io/signal
"""
    (ROOT/"docs"/"TRENDSHIFT_RANKINGS_ARCHIVE.md").write_text(doc,encoding="utf-8")

    readme_path=ROOT/"README.md"; text=readme_path.read_text(encoding="utf-8")
    marker="## Trendshift Repository of the Day / Week / Month / Year archive"
    if marker not in text:
        text += """

## Trendshift Repository of the Day / Week / Month / Year archive

- Archive index: api/v1/trendshift-rankings/index.json
- Timeframe indexes: api/v1/trendshift-rankings/{daily|weekly|monthly|yearly}/index.json
- Period snapshot: api/v1/trendshift-rankings/{timeframe}/{period-key}.json
- Repository catalogue and details: api/v1/trendshift-rankings/repositories/
- AI/ML discovery list: api/v1/trendshift-rankings/ai-machine-learning/index.json
- Coverage and source limitations: docs/TRENDSHIFT_RANKINGS_ARCHIVE.md

This is independent Trendshift ranking data, not an official GitHub awards list. The imported daily history begins in November 2026; weekly, monthly and yearly history begins in 2024.
"""
        readme_path.write_text(text,encoding="utf-8")

    api_path=ROOT/"docs"/"API_DOCUMENTATION.md"; text=api_path.read_text(encoding="utf-8")
    if "## Trendshift rankings archive" not in text:
        text += """

## Trendshift rankings archive

- trendshift-rankings/index.json â€” archive source, coverage and counts.
- trendshift-rankings/{daily|weekly|monthly|yearly}/index.json â€” available periods for each timeframe.
- trendshift-rankings/{timeframe}/{period-key}.json â€” one ranking period, including All languages and language-specific lists.
- trendshift-rankings/repositories/index.json and repositories/pages/page-NNN.json â€” unique repository catalogue.
- trendshift-rankings/repositories/details/{slug}.json â€” complete ranking appearance history for one repo.
- trendshift-rankings/ai-machine-learning/index.json â€” keyword-matched AI/ML candidates.

This is third-party Trendshift archive data, not GitHub-official awards or Git1 editorial awards. Use isPartialPeriod and coverage dates; current periods may be incomplete.
"""
        api_path.write_text(text,encoding="utf-8")

    android_path=ROOT/"docs"/"ANDROID_INTEGRATION_GUIDE.md"; text=android_path.read_text(encoding="utf-8")
    if "## Trendshift rankings integration" not in text:
        text += """

## Trendshift rankings integration

Use the top-level archive index to populate Day, Week, Month and Year tabs. Then load the corresponding timeframe index and period snapshot. Each period payload contains rankingFilters; each filter provides languageFilter and a ranked repositories array. Respect isPartialPeriod to label in-progress weeks, months and years.

Example Retrofit methods:

    @GET("api/v1/trendshift-rankings/index.json")
    Call<ApiResponse<TrendshiftRankingsIndex>> getTrendshiftRankingsIndex();

    @GET("api/v1/trendshift-rankings/{timeframe}/index.json")
    Call<ApiResponse<TrendshiftTimeframeIndex>> getTrendshiftTimeframeIndex(
        @Path("timeframe") String timeframe);

    @GET("api/v1/trendshift-rankings/{timeframe}/{periodKey}.json")
    Call<ApiResponse<TrendshiftPeriod>> getTrendshiftPeriod(
        @Path("timeframe") String timeframe,
        @Path("periodKey") String periodKey);

Use repository detailPath to load the complete ranking appearance history. The AI/ML list is keyword-based discovery and should be labelled accordingly.
"""
        android_path.write_text(text,encoding="utf-8")

    print("TREND_SHIFT_IMPORT_COMPLETE")
    print("Unique repositories:",len(profiles))
    print("Ranking appearances:",total_rows)
    print("Period files:",period_files)
    print("Source files:",raw_count)
    print("AI/ML keyword candidates:",len(ai_profiles))
    print("Existing Git1 catalogue overlap:",enriched)
    for tf in TIMEFRAMES:
        d=tf_indexes[tf]
        print(tf,d["coverageStart"],d["coverageEnd"],"periods",d["periodCount"],"entries",d["totalRankingEntries"])

if __name__=="__main__":
    main()

