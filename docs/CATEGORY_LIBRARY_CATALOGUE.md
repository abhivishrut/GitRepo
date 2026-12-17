# Git1 Category & Library Catalogue

Generated: 2026-12-16T10:43:01Z

## Scope

Git1 contains 20 repository categories plus the separate Free & Public APIs directory. This expansion adds category-specific repository and library discovery, functional subcategories, GitHub metadata snapshots, upstream documentation links and a unified search index.

The catalogue contains libraries, frameworks, CLI tools, apps and learning/reference repositories. The repositoryType field distinguishes them; not every entry is a reusable library.

## Category coverage

| Category | Repositories | Libraries | Frameworks | Tools | Applications | Subcategories |
|---|---:|---:|---:|---:|---:|---:|
| AI & Machine Learning | 271 | 19 | 24 | 23 | 193 | 7 |
| Android Development | 695 | 326 | 34 | 29 | 289 | 20 |
| APIs & Integrations | 218 | 192 | 7 | 2 | 17 | 7 |
| Automation & Productivity | 125 | 6 | 9 | 12 | 96 | 6 |
| Backend Development | 141 | 2 | 115 | 2 | 22 | 7 |
| Blockchain & Web3 | 194 | 18 | 8 | 1 | 158 | 5 |
| Cybersecurity | 210 | 1 | 1 | 190 | 15 | 7 |
| Data Science | 199 | 36 | 16 | 5 | 131 | 7 |
| Databases & Storage | 197 | 17 | 31 | 11 | 134 | 7 |
| Developer Tools | 189 | 8 | 5 | 110 | 63 | 7 |
| DevOps & Cloud | 214 | 3 | 4 | 194 | 9 | 7 |
| Game Development | 148 | 3 | 145 | 0 | 0 | 6 |
| Learning Resources | 100 | 1 | 5 | 2 | 26 | 5 |
| Networking & Infrastructure | 104 | 19 | 10 | 7 | 67 | 7 |
| Open Source Applications | 100 | 1 | 0 | 6 | 91 | 6 |
| Other | 129 | 2 | 9 | 8 | 53 | 5 |
| Programming Languages | 200 | 1 | 5 | 193 | 0 | 6 |
| Testing & Quality Assurance | 186 | 14 | 117 | 8 | 46 | 7 |
| UI/UX & Design Tools | 182 | 111 | 11 | 1 | 59 | 6 |
| Web Development | 158 | 102 | 33 | 2 | 21 | 9 |

## Android Development

Android is grouped across Kotlin and KMP, UI/Compose/Material, architecture and lifecycle, dependency injection, networking/API clients, persistence, coroutines/reactive, images/media/camera, navigation, serialization, testing, debugging, build tooling, CI/CD, analytics, security, utilities and sample apps.

The Android category combines five GitHub topic searches (android-library, jetpack-compose, android-architecture, kotlin-multiplatform and android-security), the quangpl/awesome-android-dev curated list, and 173 unique GitHub repositories parsed from prateekcode/AndroidEssentialLibraries (23 entries were marked archived by that source). The MIT license applies to the AndroidEssentialLibraries directory only, not the linked projects. Source manifests and README/LICENSE copies are retained under research-source/category-library-sources/. AndroidX is represented as one androidx/androidx monorepo record with 19 official Jetpack artifact families listed separately; those artifacts are not individual GitHub repositories.

## API resources

- Category index: api/v1/categories/index.json
- Category detail: api/v1/categories/{category-slug}.json
- Subcategory index: api/v1/categories/subcategories/index.json
- Subcategory detail: api/v1/categories/subcategories/{subcategory-id}.json
- Category collection index: api/v1/repositories/collections/index.json
- Category collection: api/v1/repositories/collections/category-{category-slug}.json
- Repository detail: api/v1/repositories/details/{slug}.json
- Full upstream README and guides: api/v1/repositories/documentation/{slug}.json
- Unified search: api/v1/search/global-index.json

## Classification and verification

GitHub metadata is a snapshot. Stars, forks, license IDs, archived state and push dates can change. GitHub topic matches and rule-based subcategory assignment are discovery heuristics, not a security audit, compatibility assessment or endorsement.

AndroidEssentialLibraries source-list entries preserve the original section, listed name, description and source-marked archive flag. Some source-list-only entries do not have a separate GitHub Search API metrics snapshot, so unavailable stars, forks, primary language or license remain null rather than being guessed. All 3,574 repository detail records were included in the README enrichment pass; 3,392 README files were fetched and 182 remain unavailable or failed. The GitHub topic discovery ran 40 queries with no query errors, adding 2,749 new detail records and linking 933 existing records.

The catalogue includes apps and learning resources where they are relevant to a category. Check repositoryType, upstream README, release history and supported platforms before selecting a dependency for production.


## AndroidX / Jetpack artifact families

The AndroidX monorepo record at repositories/details/androidx-androidx.json lists the 19 official artifact families (Compose, Material 3, Activity, Fragment, Lifecycle, Navigation, Room, DataStore, WorkManager, Paging, CameraX, Media3, Biometric, Window, Browser, Benchmark, Test and ConstraintLayout). These are grouped as artifacts/modules, not represented as separate repositories. Check the official Android developer documentation and current release notes before selecting a dependency.

## Discovery-source interpretation

GitHub topic results are ranked by the GitHub Search API's stars sort and were fetched one page per topic query. This produces a broad discovery catalogue, not a complete census of every package or a recommendation ranking. The minimum-star threshold was 25 for Android-specific topic searches and 100 for the other category searches. Archived repositories from the Android curated list are retained with source-attribution flags; verify current upstream maintenance status before use.
