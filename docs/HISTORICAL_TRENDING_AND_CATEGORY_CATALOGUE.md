# Historical Trending and Category Catalogue

## Historical archive coverage

- Requested date range: **2021-12-16 to 2026-12-15**.
- Available daily snapshots: **1740**.
- Missing calendar dates: **86** (shown as gaps; no synthetic day entries are created).
- Repository appearances across snapshots: **171,438**.
- Unique repositories in the imported history: **13,516**.
- Source-tracked language groups: go, javascript, python, rust, swift, typescript.

This dataset is a third-party archive of GitHub Trending lists, not an official GitHub Repo of the Day service and not a record of Git1's own editorial publications. A historical Trending entry is evidence that the repository appeared in the upstream archive's list for that date; it is not a Git1 endorsement, security review or quality certification.

## Historical API resources

| Resource | Path |
|---|---|
| Archive calendar/index | /api/v1/historical-trending/archive-index.json |
| Daily snapshot | /api/v1/historical-trending/daily/YYYY/MM/YYYY-MM-DD.json |
| Unique repository index | /api/v1/historical-trending/repositories/index.json |
| Repository summary pages | /api/v1/historical-trending/repositories/pages/page-NNN.json |
| Provenance | /api/v1/historical-trending/provenance.json |

Daily snapshot records contain the archive date, language group, rank within that language, repository full name, upstream description, GitHub URL, two image URLs and the original source Markdown file link. The source does not provide current stars, forks, license, release or complete technical details for every historical repository; unavailable fields are not invented. Where a historical repository is also present in the curated category catalogue, its record includes a detailPath to the richer Git1 metadata-first entry.

## Image URLs

images.ownerAvatarUrl uses the owner avatar URL returned by GitHub metadata when available, or GitHub's public profile image endpoint in historical records. images.repositoryPreviewUrl uses GitHub's generated Open Graph preview endpoint: https://opengraph.githubassets.com/1/{owner}/{repo}. The image is remote; Git1 does not bundle or claim ownership of repository artwork. Android should load images with Glide and use a placeholder/fallback if the URL is unavailable.

## Category discovery catalogue

- Git1 categories: **20**.
- Category-search metadata-first entries: **244**.
- Configured star threshold: **250**.
- Maximum results requested per category query: **15**.
- Source: GitHub public Search API, filtered to non-fork, non-archived public results and sorted by stars descending.
- Category assignment is based on the selected GitHub topic query; it is a discovery heuristic, not an expert review.

| Category | Repository count | Topic query |
| AI & Machine Learning | 15 | machine-learning |
| Android Development | 16 | android |
| APIs & Integrations | 15 | api |
| Automation & Productivity | 15 | automation |
| Backend Development | 17 | backend |
| Blockchain & Web3 | 15 | blockchain |
| Cybersecurity | 15 | security |
| Data Science | 15 | data-science |
| Databases & Storage | 15 | database |
| Developer Tools | 17 | developer-tools |
| DevOps & Cloud | 16 | devops |
| Game Development | 15 | game-engine |
| Learning Resources | 15 | awesome-list |
| Networking & Infrastructure | 15 | networking |
| Open Source Applications | 15 | self-hosted |
| Other | 15 | open-source |
| Programming Languages | 15 | compiler |
| Testing & Quality Assurance | 15 | testing |
| UI/UX & Design Tools | 15 | design-system |
| Web Development | 17 | frontend |

Every category has a collection resource at /api/v1/repositories/collections/category-{category-slug}.json. Each category candidate has a detail JSON, current GitHub metadata snapshot where supplied by Search API, owner avatar, generated repository preview URL, official GitHub/README/release/issues links, license metadata where available and a maintenance signal derived from pushed_at and archived status.

Category entries are marked contentCompletionStatus=metadata-first-editorial-review-pending. The GitHub Search API does not provide a complete README analysis, verified install guide, working examples, full dependency list or expert limitations. Those sections remain empty until editorial review; do not present these candidates as final Git1 Repo of the Day selections.

## Data provenance, attribution and reuse

- Historical archive source: https://github.com/hanishrao/trending-collection.
- Source archive README: https://github.com/hanishrao/trending-collection/blob/main/README.md.
- Historical source collection is independently maintained and is not affiliated with or endorsed by GitHub.
- GitHub repository names, descriptions, owner avatars, repository content and generated preview images remain associated with their respective upstream owners.
- GitHub API repository metadata for the historical source did not expose an SPDX license identifier at import time. Reuse/redistribution terms for the third-party archive were therefore not verified. This project records attribution and source links; obtain permission or review the source terms before redistributing the archive publicly.
- GitHub Search API snapshots should be refreshed before treating stars, forks, licenses or maintenance signals as current.
- Public repositories are not automatically safe to run. Git1 does not guarantee security or production suitability.
