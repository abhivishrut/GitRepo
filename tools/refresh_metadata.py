from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from datetime import datetime, timezone
import argparse
import json
import os
import time

ROOT = Path(__file__).resolve().parents[1]
API = ROOT / "api" / "v1"
UA = "Git1API-Metadata-Refresh/1.1"


def fetch(url):
    headers = {
        "User-Agent": UA,
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = "Bearer " + token
    with urlopen(Request(url, headers=headers), timeout=25) as response:
        return json.loads(response.read().decode("utf-8"))


def maintenance_status(repo, now):
    if repo.get("archived"):
        return "archived"
    pushed = repo.get("pushed_at")
    if not pushed:
        return "unknown"
    try:
        stamp = datetime.fromisoformat(pushed.replace("Z", "+00:00"))
        age = now - stamp
        if age.days <= 180:
            return "active"
        if age.days <= 365:
            return "maintained"
        return "low-activity"
    except Exception:
        return "unknown"


def main():
    parser = argparse.ArgumentParser(description="Refresh GitHub metadata for published repository records.")
    parser.add_argument("--slug", help="Refresh one repository slug")
    parser.add_argument("--limit", type=int, default=0,
                        help="Maximum number of repositories to refresh (0 means all)")
    parser.add_argument("--sort-by-stars", action="store_true",
                        help="Refresh the most-starred repositories first")
    args = parser.parse_args()

    files = list((API / "repositories" / "details").glob("*.json"))
    rows = []
    for path in files:
        try:
            obj = json.loads(path.read_text(encoding="utf-8-sig"))
            data = obj.get("data", {})
            full = data.get("fullName")
            if full and (not args.slug or path.stem == args.slug):
                rows.append((path, obj, data))
        except Exception as exc:
            print("SKIP", path.name, str(exc), flush=True)

    if args.sort_by_stars:
        rows.sort(key=lambda row: int(row[2].get("githubStatistics", {}).get("stars") or 0), reverse=True)
    else:
        rows.sort(key=lambda row: row[0].name.lower())
    if args.limit > 0:
        rows = rows[:args.limit]

    now_dt = datetime.now(timezone.utc)
    now = now_dt.replace(microsecond=0).isoformat().replace("+00:00", "Z")
    updated = 0
    failed = []
    rate_limited = False

    print(f"Refreshing metadata for {len(rows)} repositories.", flush=True)
    for index, (path, obj, data) in enumerate(rows, 1):
        full = data.get("fullName")
        url = "https://api.github.com/repos/" + full
        try:
            repo = fetch(url)
            stats = data.setdefault("githubStatistics", {})
            stats.update({
                "stars": repo.get("stargazers_count"),
                "forks": repo.get("forks_count"),
                "watchers": repo.get("subscribers_count"),
                "openIssuesAndPullRequests": repo.get("open_issues_count"),
                "repositorySizeKb": repo.get("size"),
                "lastPushAt": repo.get("pushed_at"),
                "createdAt": repo.get("created_at"),
                "updatedAt": repo.get("updated_at"),
                "source": "GitHub REST API",
                "sourceUrl": url,
                "checkedAt": now
            })

            tech = data.setdefault("technicalSpecifications", {})
            tech.update({
                "primaryLanguage": repo.get("language"),
                "defaultBranch": repo.get("default_branch"),
                "visibility": repo.get("visibility"),
                "archived": repo.get("archived"),
                "fork": repo.get("fork")
            })

            lic = repo.get("license") or {}
            data.setdefault("license", {}).update({
                "name": lic.get("name"),
                "spdxId": lic.get("spdx_id"),
                "url": lic.get("url"),
                "verifiedAt": now if lic else None
            })

            maintenance = data.setdefault("maintenance", {})
            maintenance.update({
                "status": maintenance_status(repo, now_dt),
                "lastPushAt": repo.get("pushed_at"),
                "archived": bool(repo.get("archived")),
                "lastVerifiedAt": now,
                "openIssuesAndPullRequests": repo.get("open_issues_count")
            })

            owner = data.setdefault("owner", {})
            owner_obj = repo.get("owner") or {}
            owner["name"] = owner_obj.get("login") or owner.get("name")
            owner["avatarUrl"] = owner_obj.get("avatar_url") or owner.get("avatarUrl")

            images = data.setdefault("images", {})
            if owner.get("avatarUrl"):
                images["ownerAvatarUrl"] = owner["avatarUrl"]
            if repo.get("full_name"):
                images["repositoryPreviewUrl"] = "https://opengraph.githubassets.com/1/" + repo["full_name"]
            images["checkedAt"] = now

            data["dataVerificationDate"] = now
            obj["generatedAt"] = now
            path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            updated += 1
            if index % 10 == 0 or index == len(rows):
                print(f"UPDATED {index}/{len(rows)} ({updated} successful)", flush=True)

        except HTTPError as exc:
            message = f"HTTP {exc.code}"
            failed.append({"repository": full, "error": message})
            if exc.code in (403, 429):
                print("GitHub API rate limit or access restriction reached; stopping this batch safely.", flush=True)
                rate_limited = True
                break
            print("FAILED", full, message, flush=True)
        except Exception as exc:
            failed.append({"repository": full, "error": str(exc)})
            print("FAILED", full, str(exc), flush=True)

    report = {
        "generatedAt": now,
        "requested": len(rows),
        "updated": updated,
        "failed": failed,
        "rateLimited": rate_limited,
        "note": "A --limit batch refreshes only the selected records. Run additional batches or provide GITHUB_TOKEN for a full-catalogue GitHub REST refresh."
    }
    report_path = ROOT / "research-source" / "metadata-refresh-report.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("METADATA_REFRESH_COMPLETE", json.dumps({
        "requested": len(rows), "updated": updated, "failed": len(failed), "rateLimited": rate_limited
    }), flush=True)


if __name__ == "__main__":
    main()
