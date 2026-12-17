# Git1API – API Documentation
API version: 1.0.0 | Base path: /api/v1/ | Format: UTF-8 JSON

## Standard response
Public resources use apiVersion, success, generatedAt, data, pagination and metadata. Static hosting errors are HTTP/hosting errors; Android must handle 404, timeout, invalid JSON and offline states.

## Resource index
| Resource | File |
|---|---|
| Remote configuration | app/config.json |
| Home feed | app/home.json |
| Navigation | app/navigation.json |
| App update information | app/app-version.json |
| Repository catalogue | repositories/index.json |
| Repository summary page | repositories/pages/page-001.json |
| Repository detail | repositories/details/{slug}.json |
| Daily edition index | daily/index.json |
| Daily edition | daily/YYYY/MM/YYYY-MM-DD.json |
| Category index | categories/index.json |
| Category detail | categories/{slug}.json |
| Languages | taxonomy/languages.json |
| Tags | taxonomy/tags.json |
| Difficulty | taxonomy/difficulty-levels.json |
| Repository types | taxonomy/repository-types.json |
| Platforms | taxonomy/platforms.json |
| Licenses | taxonomy/licenses.json |
| Maintenance status | taxonomy/maintenance-status.json |
| Search index | search/index.json |
| Archive index | archive/index.json |
| Monthly archive | archive/YYYY/MM.json |
| Collections | repositories/collections/{collection}.json |
| Data statistics | metadata/data-statistics.json |

## Repository detail
Each repository has a stable ID and slug. Other resources store IDs and detail paths rather than duplicate the full record. Core sections include overview, editorial, features, useCases, benefits, limitations, technicalSpecifications, license, githubStatistics, installationGuide, environmentConfiguration, codeExamples, apisAndSdks, resources, maintenance, contribution, alternatives, faqs and sourceReferences.

githubStatistics.checkedAt identifies the snapshot time. openIssuesAndPullRequests maps to GitHub's open_issues_count and may include pull requests.

## Daily edition rules
A published edition must contain exactly one item with isFeatured=true. featuredRepositoryId must refer to that item. Each item must reference an existing repository. Draft and scheduled editions are not included in public daily or archive indexes.

## Search and filters
search/index.json contains normalized searchable text, repository IDs and filter metadata. Search is client-side on Android. Static hosting does not process arbitrary query parameters.

## Pagination
Page files expose currentPage, pageSize, totalRecords, totalPages, hasNextPage, hasPreviousPage, nextPagePath and previousPagePath.

## Caching
Revalidate small indexes after publication. Repository detail files can be cached longer, but invalidate/revalidate after corrections. Show checkedAt for metrics.

## Error fallback
- 404: resource was not deployed or path is wrong.
- 403/429 from GitHub: metadata refresh reached a rate limit or restriction; preserve the last valid snapshot.
- 5xx/timeout: use Room cache and retry with backoff.
- Missing optional scalar: null.
- Empty collection: [].

## Historical Trending resources

- GET /api/v1/historical-trending/archive-index.json – historical coverage, month/day navigation, snapshot gaps and counts.
- GET /api/v1/historical-trending/daily/{year}/{month}/{date}.json – one archived GitHub Trending snapshot.
- GET /api/v1/historical-trending/repositories/index.json – unique repository catalogue and page map.
- GET /api/v1/historical-trending/repositories/pages/page-NNN.json – historical repository summaries with observed dates and image URLs.
- GET /api/v1/historical-trending/provenance.json – source, attribution and reuse notes.

These records are third-party GitHub Trending history, not official GitHub Repo of the Day posts and not Git1 editorial publications. Snapshot source provides repository, description, language group and rank; current stats, license and technical facts are unavailable unless a repository also appears in the category catalogue.

## Category collections

Each category collection is available at repositories/collections/category-{category-slug}.json. It contains repository IDs and card summaries, including language, stars/forks snapshots, license, image URLs, GitHub URL and detail path. Candidate selection uses public GitHub topic search results sorted by stars; topic matching is a discovery heuristic, not an endorsement.


## Upstream repository documentation

- Documentation index: repositories/documentation/index.json
- Individual docs: repositories/documentation/{repository-slug}.json
- Documentation JSON stores the fetched full README Markdown, all detected Markdown heading sections, code blocks, and additional guide files where available.
- Repository detail records link to their documentation resource and expose structured installation, usage, configuration, feature, troubleshooting, contribution, security and code-example sections when present in upstream files.


## Free & Public APIs directory

- Main index: public-apis/index.json
- Paginated summaries: public-apis/pages/page-NNN.json
- Category index: public-apis/categories/index.json
- Category detail: public-apis/categories/{category-slug}.json
- API detail: public-apis/details/{api-slug}.json
- Captured source documents: public-apis/source-documentation.json
- Source table fields include API, Description, Auth, HTTPS, CORS and optional Postman collection link. Provider-specific endpoint methods, parameters and response schemas are not in this directory table.


## Trendshift rankings archive

- trendshift-rankings/index.json â€” archive source, coverage and counts.
- trendshift-rankings/{daily|weekly|monthly|yearly}/index.json â€” available periods for each timeframe.
- trendshift-rankings/{timeframe}/{period-key}.json â€” one ranking period, including All languages and language-specific lists.
- trendshift-rankings/repositories/index.json and repositories/pages/page-NNN.json â€” unique repository catalogue.
- trendshift-rankings/repositories/details/{slug}.json â€” complete ranking appearance history for one repo.
- trendshift-rankings/ai-machine-learning/index.json â€” keyword-matched AI/ML candidates.

This is third-party Trendshift archive data, not GitHub-official awards or Git1 editorial awards. Use isPartialPeriod and coverage dates; current periods may be incomplete.

## Category subcategories and library collections

Category index: api/v1/categories/index.json. Category detail: api/v1/categories/{category-slug}.json. Subcategory index: api/v1/categories/subcategories/index.json. Subcategory detail: api/v1/categories/subcategories/{subcategory-id}.json. Category collections: api/v1/repositories/collections/category-{category-slug}.json.

The repository catalogue distinguishes libraries, frameworks, CLI tools, apps and learning resources with repositoryType. Subcategory assignments are discovery metadata, not individual editorial endorsements.
