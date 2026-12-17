from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, datetime, timedelta, timezone
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from pathlib import Path
from collections import defaultdict
import json, re, time, sys, threading

ROOT = Path(__file__).resolve().parents[1]
API = ROOT / "api" / "v1"
SOURCE_OWNER = "hanishrao"
SOURCE_REPO = "trending-collection"
SOURCE_BRANCH = "main"
START_DATE = date(2021, 12, 16)
END_DATE = date(2026, 12, 15)
BASE = f"https://cdn.jsdelivr.net/gh/{SOURCE_OWNER}/{SOURCE_REPO}@{SOURCE_BRANCH}"
SOURCE_URL = f"https://github.com/{SOURCE_OWNER}/{SOURCE_REPO}"
NOW = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
WORKERS = 12
REPO_LINE = re.compile(r"^\s*\*\s+\[([^\]]+)\]\((https?://github\.com/[^)]+)\)\s*:\s*(.*)$")
LANG_LINE = re.compile(r"^\s*####\s+(.+?)\s*$")

def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def envelope(data):
    return {"apiVersion":"1.0.0","success":True,"generatedAt":NOW,
            "data":data,"pagination":None,"metadata":{}}

def clean_description(value):
    value = value.replace("\r", " ").replace("\n", " ")
    value = re.sub(r"<[^>]+>", " ", value)
    value = re.sub(r"\s+", " ", value).strip()
    return value[:700]

def make_repo_id(full_name):
    slug = re.sub(r"[^a-z0-9]+", "-", full_name.lower()).strip("-")
    return "trend-" + slug

def fetch_day(day):
    rel = f"{day.year}/{day.isoformat()}.md"
    url = f"{BASE}/{rel}"
    req = Request(url, headers={"User-Agent":"Git1API-Historical-Importer/1.0"})
    for attempt in range(4):
        try:
            with urlopen(req, timeout=25) as response:
                raw = response.read().decode("utf-8", errors="replace")
                return day, rel, raw, None
        except HTTPError as exc:
            if exc.code == 404:
                return day, rel, None, "not-found"
            if exc.code in (429, 500, 502, 503, 504):
                time.sleep((attempt + 1) * 1.5)
                continue
            return day, rel, None, f"http-{exc.code}"
        except (URLError, TimeoutError, OSError) as exc:
            time.sleep((attempt + 1) * 1.2)
            last = str(exc)
    return day, rel, None, last if "last" in locals() else "network-error"

def parse_day(day, rel, markdown):
    language = None
    language_rank = defaultdict(int)
    rows = []
    for line in markdown.splitlines():
        lm = LANG_LINE.match(line)
        if lm:
            language = lm.group(1).strip()
            continue
        rm = REPO_LINE.match(line)
        if not rm:
            continue
        display, url, description = rm.groups()
        path = url.split("github.com/", 1)[-1].strip("/")
        parts = path.split("/")
        if len(parts) < 2:
            continue
        owner, name = parts[0], parts[1]
        full_name = owner + "/" + name
        language_rank[language or "unknown"] += 1
        rows.append({
            "repositoryId":make_repo_id(full_name),
            "fullName":full_name,
            "owner":owner,
            "name":name,
            "description":clean_description(description),
            "language":language,
            "rankInLanguage":language_rank[language or "unknown"],
            "repositoryUrl":"https://github.com/" + full_name,
            "images":{
                "ownerAvatarUrl":"https://github.com/" + owner + ".png",
                "repositoryPreviewUrl":"https://opengraph.githubassets.com/1/" + owner + "/" + name
            },
            "sourceFileUrl":f"{SOURCE_URL}/blob/{SOURCE_BRANCH}/{rel}"
        })
    return rows

def main():
    out_root = API / "historical-trending"
    days_dir = out_root / "daily"
    repo_pages_dir = out_root / "repositories" / "pages"
    days_dir.mkdir(parents=True, exist_ok=True)
    (out_root / "repositories").mkdir(parents=True, exist_ok=True)
    all_days = []
    current = START_DATE
    while current <= END_DATE:
        all_days.append(current)
        current += timedelta(days=1)

    downloaded = 0
    gaps = []
    language_groups = set()
    repo_history = {}
    total_appearances = 0
    lock = threading.Lock()

    print(f"Importing historical GitHub Trending snapshots: {START_DATE} to {END_DATE} ({len(all_days)} calendar days).", flush=True)
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        futures = [pool.submit(fetch_day, day) for day in all_days]
        for index, future in enumerate(as_completed(futures), 1):
            day, rel, markdown, error = future.result()
            if markdown is None:
                gaps.append({"date":day.isoformat(),"sourcePath":rel,"reason":error})
                continue
            rows = parse_day(day, rel, markdown)
            if not rows:
                gaps.append({"date":day.isoformat(),"sourcePath":rel,"reason":"no repository rows parsed"})
                continue
            day_obj = envelope({
                "date":day.isoformat(),
                "title":"Historical GitHub Trending Snapshot",
                "sourceType":"third-party-archived-github-trending",
                "isGit1RepoOfTheDay":False,
                "archiveLabel":"Historical GitHub Trending",
                "timezone":"UTC-date-from-source-filename",
                "collectionDate":day.isoformat(),
                "source":{"name":"Trending Collection","repositoryUrl":SOURCE_URL,"fileUrl":f"{SOURCE_URL}/blob/{SOURCE_BRANCH}/{rel}"},
                "totalRepositories":len(rows),
                "languageGroups":sorted({x["language"] for x in rows if x["language"]}),
                "repositories":rows
            })
            day_path = days_dir / str(day.year) / f"{day.month:02d}" / f"{day.isoformat()}.json"
            save(day_path, day_obj)
            with lock:
                downloaded += 1
                total_appearances += len(rows)
                for row in rows:
                    if row["language"]:
                        language_groups.add(row["language"])
                    key = row["fullName"].lower()
                    if key not in repo_history:
                        repo_history[key] = {
                            "id":row["repositoryId"],"fullName":row["fullName"],"owner":row["owner"],"name":row["name"],
                            "shortDescription":row["description"],"repositoryUrl":row["repositoryUrl"],
                            "primaryObservedLanguage":row["language"],"languagesObserved":[],
                            "firstObservedDate":day.isoformat(),"lastObservedDate":day.isoformat(),
                            "daysObserved":0,"appearanceDates":[],
                            "images":row["images"],
                            "detailPath":None
                        }
                    rec = repo_history[key]
                    rec["lastObservedDate"] = day.isoformat()
                    rec["daysObserved"] += 1
                    rec["appearanceDates"].append(day.isoformat())
                    if row["language"] and row["language"] not in rec["languagesObserved"]:
                        rec["languagesObserved"].append(row["language"])
                    if not rec.get("shortDescription") and row["description"]:
                        rec["shortDescription"] = row["description"]
            if index % 100 == 0:
                print(f"Processed {index}/{len(all_days)} source dates; available days={downloaded}; unique repositories={len(repo_history)}.", flush=True)

    unique_rows = sorted(repo_history.values(), key=lambda x:(-x["daysObserved"], x["fullName"].lower()))
    page_size = 500
    page_count = max(1, (len(unique_rows) + page_size - 1) // page_size)
    for page in range(page_count):
        rows = unique_rows[page*page_size:(page+1)*page_size]
        save(repo_pages_dir / f"page-{page+1:03}.json", envelope({
            "repositories":rows,
            "page":page+1,
            "pageSize":page_size,
            "totalRepositories":len(unique_rows)
        }))
    save(out_root / "repositories" / "index.json", envelope({
        "totalRepositories":len(unique_rows),
        "totalAppearances":total_appearances,
        "pageSize":page_size,
        "totalPages":page_count,
        "sort":"daysObserved descending, then fullName ascending",
        "pages":[{"page":i+1,"path":f"/api/v1/historical-trending/repositories/pages/page-{i+1:03}.json"} for i in range(page_count)]
    }))

    available_days = []
    for day in all_days:
        p = days_dir / str(day.year) / f"{day.month:02d}" / f"{day.isoformat()}.json"
        if p.exists():
            available_days.append({"date":day.isoformat(),"totalRepositories":len(load_json(p)["data"]["repositories"]),
              "path":f"/api/v1/historical-trending/daily/{day.year}/{day.month:02d}/{day.isoformat()}.json"})
    month_map = defaultdict(list)
    for item in available_days:
        month_map[item["date"][:7]].append(item)
    monthly = [{"month":m,"daysAvailable":len(rows),"days":rows} for m,rows in sorted(month_map.items())]
    save(out_root / "archive-index.json", envelope({
        "sourceName":"Trending Collection",
        "sourceRepositoryUrl":SOURCE_URL,
        "coverageStart":START_DATE.isoformat(),
        "coverageEnd":END_DATE.isoformat(),
        "calendarDaysRequested":len(all_days),
        "availableSnapshotDays":downloaded,
        "missingSnapshotDays":len(gaps),
        "totalRepositoryAppearances":total_appearances,
        "uniqueRepositories":len(unique_rows),
        "trackedLanguageGroups":sorted(language_groups),
        "months":monthly,
        "isOfficialGitHubRepoOfTheDayArchive":False,
        "interpretation":"Third-party daily GitHub Trending snapshots. These are not Git1 editorial Repo of the Day publications and are not an official GitHub archive.",
        "sourceTerms":"The source repository had no license identifier exposed by GitHub's repository metadata at import time. Retain attribution and verify reuse permissions before redistribution of source text.",
        "gaps":gaps
    }))
    save(out_root / "provenance.json", envelope({
        "sourceName":"Trending Collection",
        "sourceRepositoryUrl":SOURCE_URL,
        "sourceReadmeUrl":SOURCE_URL+"/blob/main/README.md",
        "sourceDailyArchivePattern":SOURCE_URL+"/blob/main/YYYY/YYYY-MM-DD.md",
        "sourceRetrievedAt":NOW,
        "requestedRange":{"from":START_DATE.isoformat(),"through":END_DATE.isoformat()},
        "availableSnapshotDays":downloaded,
        "missingSnapshotDays":len(gaps),
        "trackedLanguageGroups":sorted(language_groups),
        "sourceScope":"Six featured programming-language groups in the upstream archive, with daily ranked repository rows. The precise groups vary by snapshot.",
        "officialGitHubArchive":False,
        "officialGit1Publication":False,
        "reuseLicense":"No SPDX license was returned by GitHub repository metadata at import time; source terms require review.",
        "attribution":"Historical trending rows derived from the public Trending Collection archive by hanishrao. GitHub repository names, owner avatars and social preview graphics remain associated with their respective owners."
    }))
    save(ROOT / "research-source" / "historical-import-report.json", {
        "generatedAt":NOW,
        "dateRange":{"from":START_DATE.isoformat(),"through":END_DATE.isoformat()},
        "calendarDaysRequested":len(all_days),
        "availableSnapshotDays":downloaded,
        "missingSnapshotDays":len(gaps),
        "totalRepositoryAppearances":total_appearances,
        "uniqueRepositories":len(unique_rows),
        "languageGroups":sorted(language_groups),
        "gaps":gaps
    })
    print("")
    print("HISTORICAL IMPORT COMPLETE")
    print("Available dates:",downloaded,"/",len(all_days))
    print("Repository appearances:",total_appearances)
    print("Unique repositories:",len(unique_rows))
    print("Language groups:",", ".join(sorted(language_groups)))
    print("Missing dates:",len(gaps))
    print("Output:",out_root)

def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

if __name__ == "__main__":
    main()
