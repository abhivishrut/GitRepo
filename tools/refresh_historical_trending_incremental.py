from __future__ import annotations

from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import importlib.util
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
API = ROOT / "api" / "v1"
OUT = API / "historical-trending"
DAYS = OUT / "daily"
NOW = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
END_DATE = datetime.now(timezone.utc).date() - timedelta(days=1)
WORKERS = 8

spec = importlib.util.spec_from_file_location("git1_historical_importer", ROOT / "tools" / "import_historical_trending.py")
source = importlib.util.module_from_spec(spec)
spec.loader.exec_module(source)


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def save(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def day_path(day: date) -> Path:
    return DAYS / str(day.year) / f"{day.month:02d}" / f"{day.isoformat()}.json"


def import_day(day: date) -> dict:
    rel = f"{day.year}/{day.isoformat()}.md"
    _, _, markdown, error = source.fetch_day(day)
    if markdown is None:
        return {"date": day.isoformat(), "error": error}
    rows = source.parse_day(day, rel, markdown)
    if not rows:
        return {"date": day.isoformat(), "error": "no repository rows parsed"}
    payload = source.envelope({
        "date": day.isoformat(),
        "title": "Historical GitHub Trending Snapshot",
        "sourceType": "third-party-archived-github-trending",
        "isGit1RepoOfTheDay": False,
        "archiveLabel": "Historical GitHub Trending",
        "timezone": "UTC-date-from-source-filename",
        "collectionDate": day.isoformat(),
        "source": {
            "name": "Trending Collection",
            "repositoryUrl": source.SOURCE_URL,
            "fileUrl": f"{source.SOURCE_URL}/blob/{source.SOURCE_BRANCH}/{rel}"
        },
        "totalRepositories": len(rows),
        "languageGroups": sorted({x["language"] for x in rows if x.get("language")}),
        "repositories": rows
    })
    save(day_path(day), payload)
    return {"date": day.isoformat(), "records": len(rows)}


def main():
    index_path = OUT / "archive-index.json"
    previous = load(index_path).get("data", {}) if index_path.exists() else {}
    coverage_start = date.fromisoformat(previous.get("coverageStart", source.START_DATE.isoformat()))
    previous_end = date.fromisoformat(previous.get("coverageEnd", source.END_DATE.isoformat()))
    if END_DATE < previous_end:
        raise SystemExit(f"Source end date {END_DATE} is before saved archive coverage {previous_end}")

    missing = []
    day = previous_end + timedelta(days=1)
    while day <= END_DATE:
        if not day_path(day).exists():
            missing.append(day)
        day += timedelta(days=1)

    print(f"Historical Trending incremental refresh: {previous_end} -> {END_DATE}; missing snapshots={len(missing)}", flush=True)
    results = []
    if missing:
        with ThreadPoolExecutor(max_workers=WORKERS) as pool:
            futures = {pool.submit(import_day, item): item for item in missing}
            for future in as_completed(futures):
                try:
                    row = future.result()
                except Exception as exc:
                    row = {"date": futures[future].isoformat(), "error": str(exc)}
                results.append(row)
                print("SNAPSHOT", json.dumps(row, ensure_ascii=False), flush=True)

    all_days = []
    repo_history = {}
    language_groups = set()
    total_appearances = 0
    gaps = list(previous.get("gaps", []))
    gap_dates = {item.get("date") for item in gaps}
    available = 0

    current = coverage_start
    while current <= END_DATE:
        path = day_path(current)
        if not path.exists():
            if current.isoformat() not in gap_dates:
                gaps.append({
                    "date": current.isoformat(),
                    "sourcePath": f"{current.year}/{current.isoformat()}.md",
                    "reason": "not-found-or-unavailable"
                })
            current += timedelta(days=1)
            continue

        payload = load(path)
        rows = payload.get("data", {}).get("repositories", [])
        available += 1
        all_days.append({
            "date": current.isoformat(),
            "totalRepositories": len(rows),
            "path": f"/api/v1/historical-trending/daily/{current.year}/{current.month:02d}/{current.isoformat()}.json"
        })
        total_appearances += len(rows)

        for row in rows:
            language = row.get("language")
            if language:
                language_groups.add(language)
            full_name = (row.get("fullName") or "").strip()
            if not full_name:
                continue
            key = full_name.lower()
            if key not in repo_history:
                repo_history[key] = {
                    "id": row.get("repositoryId"),
                    "fullName": full_name,
                    "owner": row.get("owner", ""),
                    "name": row.get("name", ""),
                    "shortDescription": row.get("description", ""),
                    "repositoryUrl": row.get("repositoryUrl", ""),
                    "primaryObservedLanguage": language,
                    "languagesObserved": [],
                    "firstObservedDate": current.isoformat(),
                    "lastObservedDate": current.isoformat(),
                    "daysObserved": 0,
                    "appearanceDates": [],
                    "images": row.get("images", {}),
                    "detailPath": None
                }
            record = repo_history[key]
            record["lastObservedDate"] = current.isoformat()
            record["daysObserved"] += 1
            record["appearanceDates"].append(current.isoformat())
            if language and language not in record["languagesObserved"]:
                record["languagesObserved"].append(language)
            if not record.get("shortDescription") and row.get("description"):
                record["shortDescription"] = row["description"]
        current += timedelta(days=1)

    unique_rows = sorted(repo_history.values(), key=lambda row: (-row["daysObserved"], row["fullName"].lower()))
    page_size = 500
    page_count = max(1, (len(unique_rows) + page_size - 1) // page_size)
    pages = OUT / "repositories" / "pages"
    for page in range(page_count):
        rows = unique_rows[page * page_size:(page + 1) * page_size]
        save(pages / f"page-{page + 1:03}.json", source.envelope({
            "repositories": rows,
            "page": page + 1,
            "pageSize": page_size,
            "totalRepositories": len(unique_rows)
        }))
    for old_page in pages.glob("page-*.json"):
        try:
            n = int(old_page.stem.split("-")[1])
            if n > page_count:
                old_page.unlink()
        except Exception:
            pass

    save(OUT / "repositories" / "index.json", source.envelope({
        "totalRepositories": len(unique_rows),
        "totalAppearances": total_appearances,
        "pageSize": page_size,
        "totalPages": page_count,
        "sort": "daysObserved descending, then fullName ascending",
        "pages": [
            {"page": i + 1, "path": f"/api/v1/historical-trending/repositories/pages/page-{i + 1:03}.json"}
            for i in range(page_count)
        ]
    }))

    gaps.sort(key=lambda row: row.get("date", ""))
    month_map = defaultdict(list)
    for item in all_days:
        month_map[item["date"][:7]].append(item)
    monthly = [
        {"month": month, "daysAvailable": len(rows), "days": rows}
        for month, rows in sorted(month_map.items())
    ]
    save(index_path, source.envelope({
        "sourceName": "Trending Collection",
        "sourceRepositoryUrl": source.SOURCE_URL,
        "coverageStart": coverage_start.isoformat(),
        "coverageEnd": END_DATE.isoformat(),
        "calendarDaysRequested": (END_DATE - coverage_start).days + 1,
        "availableSnapshotDays": available,
        "missingSnapshotDays": len(gaps),
        "totalRepositoryAppearances": total_appearances,
        "uniqueRepositories": len(unique_rows),
        "trackedLanguageGroups": sorted(language_groups),
        "months": monthly,
        "isOfficialGitHubRepoOfTheDayArchive": False,
        "interpretation": "Third-party daily GitHub Trending snapshots. These are not Git1 editorial Repo of the Day publications and are not an official GitHub archive.",
        "sourceTerms": "No SPDX license was returned by GitHub repository metadata at import time; retain attribution and verify reuse permissions before redistribution of source text.",
        "gaps": gaps
    }))
    save(OUT / "provenance.json", source.envelope({
        "sourceName": "Trending Collection",
        "sourceRepositoryUrl": source.SOURCE_URL,
        "sourceReadmeUrl": source.SOURCE_URL + "/blob/main/README.md",
        "sourceDailyArchivePattern": source.SOURCE_URL + "/blob/main/YYYY/YYYY-MM-DD.md",
        "sourceRetrievedAt": NOW,
        "requestedRange": {"from": coverage_start.isoformat(), "through": END_DATE.isoformat()},
        "availableSnapshotDays": available,
        "missingSnapshotDays": len(gaps),
        "trackedLanguageGroups": sorted(language_groups),
        "sourceScope": "Six featured programming-language groups in the upstream archive, with daily ranked repository rows. The precise groups vary by snapshot.",
        "officialGitHubArchive": False,
        "officialGit1Publication": False,
        "reuseLicense": "No SPDX license was returned by GitHub repository metadata at import time; source terms require review.",
        "attribution": "Historical trending rows derived from the public Trending Collection archive by hanishrao. GitHub repository names, owner avatars and social preview graphics remain associated with their respective owners."
    }))
    report = {
        "generatedAt": NOW,
        "dateRange": {"from": coverage_start.isoformat(), "through": END_DATE.isoformat()},
        "calendarDaysRequested": (END_DATE - coverage_start).days + 1,
        "availableSnapshotDays": available,
        "missingSnapshotDays": len(gaps),
        "totalRepositoryAppearances": total_appearances,
        "uniqueRepositories": len(unique_rows),
        "languageGroups": sorted(language_groups),
        "incrementalFetches": results,
        "gaps": gaps
    }
    save(ROOT / "research-source" / "historical-import-report.json", report)
    print("HISTORICAL_INCREMENTAL_REFRESH_COMPLETE")
    print(json.dumps({
        "coverageEnd": END_DATE.isoformat(),
        "newSnapshots": sum(1 for row in results if row.get("records")),
        "availableDays": available,
        "uniqueRepositories": len(unique_rows),
        "appearances": total_appearances,
        "gaps": len(gaps)
    }, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
