from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from urllib.parse import urlparse
import hashlib
import json
import re
import time

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / "research-source"
TREND_ROOT = RESEARCH / "trendshift"
PUBLIC_ROOT = RESEARCH / "public-apis"
CATEGORY_ROOT = RESEARCH / "category-library-sources"
STAMP = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
UA = "GitRepo-API-Source-Refresh/1.0"

TREND_BASE = "https://quantavil.github.io/trendshift/data"
PUBLIC_BASE = "https://raw.githubusercontent.com/public-apis/public-apis/master"
ANDROID_AWESOME_BASE = "https://raw.githubusercontent.com/quangpl/awesome-android-dev/main"
ANDROID_ESSENTIAL_BASE = "https://raw.githubusercontent.com/prateekcode/AndroidEssentialLibraries/main"


def fetch(url: str, attempts: int = 4) -> tuple[bytes, dict]:
    last_error = None
    for attempt in range(attempts):
        try:
            req = Request(url, headers={"User-Agent": UA, "Accept": "application/json, text/plain, */*"})
            with urlopen(req, timeout=45) as response:
                return response.read(), dict(response.headers.items())
        except HTTPError as exc:
            last_error = exc
            if exc.code not in (408, 425, 429, 500, 502, 503, 504) or attempt == attempts - 1:
                break
            time.sleep(min(2 ** attempt, 12))
        except Exception as exc:
            last_error = exc
            if attempt == attempts - 1:
                break
            time.sleep(min(2 ** attempt, 12))
    raise RuntimeError(f"GET {url} failed: {last_error}")


def write_bytes(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".refresh-tmp")
    tmp.write_bytes(data)
    tmp.replace(path)


def refresh_trendshift() -> dict:
    index_bytes, index_headers = fetch(f"{TREND_BASE}/index.json")
    index = json.loads(index_bytes.decode("utf-8"))
    files = index.get("files", {})
    if not files:
        raise RuntimeError("Trendshift index has no files map")

    jobs = []
    for key, expected_count in files.items():
        timeframe, _, language = key.partition("-")
        if timeframe not in ("daily", "weekly", "monthly", "yearly") or not language:
            raise RuntimeError(f"Unexpected Trendshift source key: {key}")
        url = f"{TREND_BASE}/{timeframe}/{key}.json"
        target = TREND_ROOT / timeframe / f"{key}.json"
        jobs.append((key, expected_count, url, target))

    results = []
    failures = []
    def one(job):
        key, expected, url, target = job
        raw, headers = fetch(url)
        rows = json.loads(raw.decode("utf-8"))
        if not isinstance(rows, list):
            raise RuntimeError(f"{key}: expected JSON array")
        if len(rows) != int(expected):
            raise RuntimeError(f"{key}: index says {expected} rows, payload has {len(rows)}")
        if rows:
            required = {"period_key", "rank", "full_name", "timeframe", "language_filter"}
            missing = required.difference(rows[0])
            if missing:
                raise RuntimeError(f"{key}: missing source fields {sorted(missing)}")
        write_bytes(target, raw)
        period_keys = [str(row.get("period_key", "")) for row in rows if row.get("period_key")]
        results.append({
            "file": key,
            "records": len(rows),
            "periodStart": min(period_keys) if period_keys else None,
            "periodEnd": max(period_keys) if period_keys else None,
            "bytes": len(raw),
            "lastModified": headers.get("Last-Modified")
        })
        return key

    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(one, job): job[0] for job in jobs}
        for future in as_completed(futures):
            try:
                future.result()
            except Exception as exc:
                failures.append({"file": futures[future], "error": str(exc)})
    if failures:
        raise RuntimeError("Trendshift source refresh incomplete: " + json.dumps(failures, ensure_ascii=False))

    write_bytes(TREND_ROOT / "index.json", index_bytes)
    results.sort(key=lambda row: row["file"])
    summary = {
        "source": TREND_BASE,
        "downloadedAt": STAMP,
        "sourceLastModified": index_headers.get("Last-Modified"),
        "index": index,
        "summary": results,
        "totalFiles": len(results),
        "totalRecords": sum(row["records"] for row in results),
        "failures": []
    }
    (TREND_ROOT / "download-summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return {
        "files": len(results),
        "records": summary["totalRecords"],
        "sourceLastModified": summary["sourceLastModified"],
        "dailyAllLatest": next((row["periodEnd"] for row in results if row["file"] == "daily-all"), None)
    }


def refresh_text_sources() -> dict:
    sources = {
        PUBLIC_ROOT / "README.md": f"{PUBLIC_BASE}/README.md",
        PUBLIC_ROOT / "CONTRIBUTING.md": f"{PUBLIC_BASE}/CONTRIBUTING.md",
        PUBLIC_ROOT / "LICENSE": f"{PUBLIC_BASE}/LICENSE",
        CATEGORY_ROOT / "awesome-android-dev" / "README.md": f"{ANDROID_AWESOME_BASE}/README.md",
        CATEGORY_ROOT / "awesome-android-dev" / "CONTRIBUTING.md": f"{ANDROID_AWESOME_BASE}/CONTRIBUTING.md",
        CATEGORY_ROOT / "awesome-android-dev" / "LICENSE": f"{ANDROID_AWESOME_BASE}/LICENSE",
        CATEGORY_ROOT / "android-essential-libraries" / "README.md": f"{ANDROID_ESSENTIAL_BASE}/README.md",
        CATEGORY_ROOT / "android-essential-libraries" / "LICENSE": f"{ANDROID_ESSENTIAL_BASE}/LICENSE"
    }
    metadata = []
    for target, url in sources.items():
        raw, headers = fetch(url)
        if not raw.strip():
            raise RuntimeError(f"Empty upstream source: {url}")
        write_bytes(target, raw)
        metadata.append({
            "path": str(target.relative_to(ROOT)),
            "url": url,
            "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "lastModified": headers.get("Last-Modified")
        })

    # Rebuild the Awesome Android source manifest from the current upstream README.
    readme_path = CATEGORY_ROOT / "awesome-android-dev" / "README.md"
    text = readme_path.read_text(encoding="utf-8-sig")
    current_section = ""
    seen = set()
    repositories = []
    for line in text.splitlines():
        heading = re.match(r"^\s{0,3}(#{2,4})\s+(.+?)\s*#*\s*$", line)
        if heading:
            current_section = heading.group(2).strip()
            continue
        if not current_section or current_section.lower() in {
            "contents", "official resources", "contributing", "license"
        }:
            continue
        m = re.search(r"\[([^\]]+)\]\((https://github\.com/[^)]+)\)", line)
        if not m:
            continue
        display_name, url = m.groups()
        parsed = urlparse(url)
        parts = [part for part in parsed.path.strip("/").split("/") if part]
        if len(parts) < 2:
            continue
        full_name = parts[0] + "/" + parts[1]
        if full_name.lower() in seen or full_name.lower() in {
            "quangpl/awesome-android-dev", "quangpl/awesome-android-dev"
        }:
            continue
        seen.add(full_name.lower())
        description = ""
        tail = line[m.end():].strip()
        for separator in (" - ", " — ", ": "):
            if separator in tail:
                description = tail.split(separator, 1)[1].strip()
                break
        repositories.append({
            "section": current_section,
            "name": display_name.strip(),
            "fullName": full_name,
            "repositoryUrl": "https://github.com/" + full_name,
            "description": description
        })

    manifest = {
        "sourceRepository": "https://github.com/quangpl/awesome-android-dev",
        "sourceReadmeUrl": f"{ANDROID_AWESOME_BASE}/README.md",
        "sourceLicense": "MIT",
        "fetchedAt": STAMP,
        "records": len(repositories),
        "repositories": repositories
    }
    manifest_path = CATEGORY_ROOT / "android-awesome-source.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    (RESEARCH / "external-source-refresh-report.json").write_text(
        json.dumps({"generatedAt": STAMP, "sources": metadata,
                    "androidAwesomeRepositories": len(repositories)}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8"
    )
    return {"files": len(metadata), "androidAwesomeRepositories": len(repositories)}


def main() -> None:
    print("Refreshing Trendshift source snapshots...", flush=True)
    trend = refresh_trendshift()
    print("TREND_SHIFT_SOURCE_REFRESH", json.dumps(trend, ensure_ascii=False), flush=True)
    print("Refreshing public-API and Android curated source documents...", flush=True)
    text = refresh_text_sources()
    print("TEXT_SOURCE_REFRESH", json.dumps(text, ensure_ascii=False), flush=True)
    print("EXTERNAL_SOURCE_REFRESH_COMPLETE", flush=True)


if __name__ == "__main__":
    main()
