from pathlib import Path
from datetime import datetime, timezone
import json

ROOT=Path(__file__).resolve().parents[1]
API=ROOT/"api"/"v1"
NOW=datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00","Z")

def load(p): return json.loads(p.read_text(encoding="utf-8-sig"))
def save(p,d): p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def append_once(path, marker, text):
    old=path.read_text(encoding="utf-8",errors="replace") if path.exists() else ""
    if marker in old: return
    path.write_text(old.rstrip()+"\n\n"+text.strip()+"\n",encoding="utf-8")

def main():
    hist=load(API/"historical-trending"/"archive-index.json")["data"]
    discovery=load(API/"metadata"/"category-discovery.json")["data"]
    cats=load(API/"categories"/"index.json")["data"]["categories"]
    details=list((API/"repositories"/"details").glob("*.json"))
    category_records=[p for p in details if load(p).get("data",{}).get("isCategoryCatalogueEntry")]
    day_count=hist.get("availableSnapshotDays",0)
    total_appearances=hist.get("totalRepositoryAppearances",0)
    unique=hist.get("uniqueRepositories",0)
    gaps=hist.get("missingSnapshotDays",0)
    lines=[
      "# Historical Trending and Category Catalogue",
      "",
      "## Historical archive coverage",
      "",
      f"- Requested date range: **{hist.get('coverageStart')} to {hist.get('coverageEnd')}**.",
      f"- Available daily snapshots: **{day_count}**.",
      f"- Missing calendar dates: **{gaps}** (shown as gaps; no synthetic day entries are created).",
      f"- Repository appearances across snapshots: **{total_appearances:,}**.",
      f"- Unique repositories in the imported history: **{unique:,}**.",
      "- Source-tracked language groups: "+", ".join(hist.get("trackedLanguageGroups",[]))+".",
      "",
      "This dataset is a third-party archive of GitHub Trending lists, not an official GitHub Repo of the Day service and not a record of Git1's own editorial publications. A historical Trending entry is evidence that the repository appeared in the upstream archive's list for that date; it is not a Git1 endorsement, security review or quality certification.",
      "",
      "## Historical API resources",
      "",
      "| Resource | Path |",
      "|---|---|",
      "| Archive calendar/index | /api/v1/historical-trending/archive-index.json |",
      "| Daily snapshot | /api/v1/historical-trending/daily/YYYY/MM/YYYY-MM-DD.json |",
      "| Unique repository index | /api/v1/historical-trending/repositories/index.json |",
      "| Repository summary pages | /api/v1/historical-trending/repositories/pages/page-NNN.json |",
      "| Provenance | /api/v1/historical-trending/provenance.json |",
      "",
      "Daily snapshot records contain the archive date, language group, rank within that language, repository full name, upstream description, GitHub URL, two image URLs and the original source Markdown file link. The source does not provide current stars, forks, license, release or complete technical details for every historical repository; unavailable fields are not invented. Where a historical repository is also present in the curated category catalogue, its record includes a detailPath to the richer Git1 metadata-first entry.",
      "",
      "## Image URLs",
      "",
      "images.ownerAvatarUrl uses the owner avatar URL returned by GitHub metadata when available, or GitHub's public profile image endpoint in historical records. images.repositoryPreviewUrl uses GitHub's generated Open Graph preview endpoint: https://opengraph.githubassets.com/1/{owner}/{repo}. The image is remote; Git1 does not bundle or claim ownership of repository artwork. Android should load images with Glide and use a placeholder/fallback if the URL is unavailable.",
      "",
      "## Category discovery catalogue",
      "",
      f"- Git1 categories: **{len(cats)}**.",
      f"- Category-search metadata-first entries: **{len(category_records)}**.",
      f"- Configured star threshold: **{discovery.get('minimumStars')}**.",
      f"- Maximum results requested per category query: **{discovery.get('perCategoryLimit')}**.",
      "- Source: GitHub public Search API, filtered to non-fork, non-archived public results and sorted by stars descending.",
      "- Category assignment is based on the selected GitHub topic query; it is a discovery heuristic, not an expert review.",
      "",
      "| Category | Repository count | Topic query |"
    ]
    for c in cats:
        slug=c["slug"]
        try: cd=load(API/"categories"/(slug+".json"))["data"]
        except Exception: cd=c
        meta=(discovery.get("categories") or {}).get(slug,{})
        lines.append(f"| {c['name']} | {cd.get('repositoryCount',0)} | {meta.get('githubTopic','')} |")
    lines += [
      "",
      "Every category has a collection resource at /api/v1/repositories/collections/category-{category-slug}.json. Each category candidate has a detail JSON, current GitHub metadata snapshot where supplied by Search API, owner avatar, generated repository preview URL, official GitHub/README/release/issues links, license metadata where available and a maintenance signal derived from pushed_at and archived status.",
      "",
      "Category entries are marked contentCompletionStatus=metadata-first-editorial-review-pending. The GitHub Search API does not provide a complete README analysis, verified install guide, working examples, full dependency list or expert limitations. Those sections remain empty until editorial review; do not present these candidates as final Git1 Repo of the Day selections.",
      "",
      "## Data provenance, attribution and reuse",
      "",
      f"- Historical archive source: {hist.get('sourceRepositoryUrl')}.",
      f"- Source archive README: {hist.get('sourceRepositoryUrl')}/blob/main/README.md.",
      "- Historical source collection is independently maintained and is not affiliated with or endorsed by GitHub.",
      "- GitHub repository names, descriptions, owner avatars, repository content and generated preview images remain associated with their respective upstream owners.",
      "- GitHub API repository metadata for the historical source did not expose an SPDX license identifier at import time. Reuse/redistribution terms for the third-party archive were therefore not verified. This project records attribution and source links; obtain permission or review the source terms before redistributing the archive publicly.",
      "- GitHub Search API snapshots should be refreshed before treating stars, forks, licenses or maintenance signals as current.",
      "- Public repositories are not automatically safe to run. Git1 does not guarantee security or production suitability."
    ]
    doc_path=ROOT/"docs"/"HISTORICAL_TRENDING_AND_CATEGORY_CATALOGUE.md"
    doc_path.parent.mkdir(parents=True,exist_ok=True)
    doc_path.write_text("\n".join(lines)+"\n",encoding="utf-8")

    append_once(ROOT/"README.md","## Historical Trending and Category Catalogue", """## Historical Trending and Category Catalogue

See docs/HISTORICAL_TRENDING_AND_CATEGORY_CATALOGUE.md for source coverage, missing-date gaps, image URLs, category selection methodology and reuse cautions.

Key resources:
- api/v1/historical-trending/archive-index.json
- api/v1/historical-trending/daily/YYYY/MM/YYYY-MM-DD.json
- api/v1/historical-trending/repositories/index.json
- api/v1/metadata/category-discovery.json
- api/v1/repositories/collections/category-{category-slug}.json

Historical trending is a third-party archive, not Git1's original Repo of the Day history. The actual Git1 daily publication index remains separate and only contains editions you explicitly publish.""")
    append_once(ROOT/"docs"/"API_DOCUMENTATION.md","## Historical Trending resources", """## Historical Trending resources

- GET /api/v1/historical-trending/archive-index.json – historical coverage, month/day navigation, snapshot gaps and counts.
- GET /api/v1/historical-trending/daily/{year}/{month}/{date}.json – one archived GitHub Trending snapshot.
- GET /api/v1/historical-trending/repositories/index.json – unique repository catalogue and page map.
- GET /api/v1/historical-trending/repositories/pages/page-NNN.json – historical repository summaries with observed dates and image URLs.
- GET /api/v1/historical-trending/provenance.json – source, attribution and reuse notes.

These records are third-party GitHub Trending history, not official GitHub Repo of the Day posts and not Git1 editorial publications. Snapshot source provides repository, description, language group and rank; current stats, license and technical facts are unavailable unless a repository also appears in the category catalogue.

## Category collections

Each category collection is available at repositories/collections/category-{category-slug}.json. It contains repository IDs and card summaries, including language, stars/forks snapshots, license, image URLs, GitHub URL and detail path. Candidate selection uses public GitHub topic search results sorted by stars; topic matching is a discovery heuristic, not an endorsement.""")
    append_once(ROOT/"docs"/"ANDROID_INTEGRATION_GUIDE.md","## Historical Trending and category collections", """## Historical Trending and category collections

Use GET api/v1/historical-trending/archive-index.json to populate the historical calendar. Each month contains available snapshot dates and a path to that date's JSON file. Missing dates are explicit gaps; do not render them as days with zero repositories.

Use GET api/v1/historical-trending/daily/{year}/{month}/{date}.json to load all repositories from a selected historical day. The record contains languageGroups and a repositories array with fullName, description, language, rankInLanguage, repositoryUrl, images.ownerAvatarUrl, images.repositoryPreviewUrl, and sourceFileUrl.

Use GET api/v1/historical-trending/repositories/index.json followed by its paged paths to browse unique repositories and their observed history. Some records include a detailPath when the same repository is present in the richer category catalogue; otherwise open the upstream GitHub URL or display the available historical summary.

Use GET api/v1/repositories/collections/index.json for the categories list, then load repositories/collections/category-{category-slug}.json for category repository cards.

For images, load images.repositoryPreviewUrl first, then fallback to images.ownerAvatarUrl and a local placeholder. Treat remote image URLs as third-party content and do not assume every social preview is available.

Historical Trending is a third-party archive and must be labelled separately from Git1's own Repo of the Day content.""")
    append_once(ROOT/"CHANGELOG.md","## Historical archive and category catalogue expansion", f"""## Historical archive and category catalogue expansion – {NOW[:10]}
- Imported five-year historical GitHub Trending snapshot data into a separate API module.
- Added daily snapshots, unique repository pages, image URLs and source provenance.
- Added category-specific public GitHub Search API discovery collections.
- Kept Git1's own Repo of the Day publication archive separate from third-party historical trending data.
""")

    attr_path=API/"legal"/"attributions.json"
    attr=load(attr_path)
    items=attr["data"].setdefault("items",[])
    if not any(x.get("name")=="hanishrao/trending-collection" for x in items):
        items.append({"name":"hanishrao/trending-collection","repositoryUrl":"https://github.com/hanishrao/trending-collection",
          "license":None,"licenseUrl":None,"sourceType":"third-party historical GitHub Trending archive",
          "note":"GitHub API repository metadata did not expose an SPDX license identifier at import time. Attribution and source links are retained; verify reuse permissions before public redistribution."})
    attr["generatedAt"]=NOW
    save(attr_path,attr)
    policy_path=API/"legal"/"content-policy.json"
    policy=load(policy_path)
    rules=policy["data"].setdefault("rules",[])
    extra="Historical GitHub Trending snapshots are third-party records, not Git1's original Repo of the Day publications. Keep their provenance and label visible."
    if extra not in rules: rules.append(extra)
    policy["generatedAt"]=NOW
    save(policy_path,policy)

    print("Expansion documentation and attribution updated.")
    print("Historical dates:",day_count,"Unique historical repositories:",unique)
    print("Category detail records:",len(category_records),"Categories:",len(cats))

if __name__=="__main__":
    main()
