# GitRepo

## Trendshift Repository of the Day / Week / Month / Year archive

- Archive index: api/v1/trendshift-rankings/index.json
- Timeframe indexes: api/v1/trendshift-rankings/{daily|weekly|monthly|yearly}/index.json
- Period snapshot: api/v1/trendshift-rankings/{timeframe}/{period-key}.json
- Repository catalogue and details: api/v1/trendshift-rankings/repositories/
- AI/ML discovery list: api/v1/trendshift-rankings/ai-machine-learning/index.json
- Coverage and source limitations: docs/TRENDSHIFT_RANKINGS_ARCHIVE.md

This is independent Trendshift ranking data, not an official GitHub awards list. The imported daily history begins in November 2026; weekly, monthly and yearly history begins in 2024.


## Repository documentation enrichment

- Full upstream README Markdown and fetched guide files: api/v1/repositories/documentation/{repository-slug}.json
- Documentation index: api/v1/repositories/documentation/index.json
- Repository guide enrichment report: research-source/repository-documentation-import-report.json
- Structured fields on each repository detail include whyThisRepository, usageGuideFromUpstream, installationGuideFromUpstream, configurationGuideFromUpstream, featuresFromUpstream, troubleshootingFromUpstream, codeExamplesFromUpstream, contributionGuideFromUpstream and securityInformationFromUpstream.


## Free & Public APIs Directory

- All source entries: api/v1/public-apis/index.json
- API detail records: api/v1/public-apis/details/{api-slug}.json
- Source categories: api/v1/public-apis/categories/index.json
- Original README, contributor guide and source license: api/v1/public-apis/source-documentation.json
- Directory guide: docs/FREE_PUBLIC_APIS_DIRECTORY.md


## Repository documentation coverage

See docs/REPOSITORY_DOCUMENTATION_ENRICHMENT.md for the latest measured README, guide, code example and extracted-section coverage. Complete fetched upstream Markdown is stored under api/v1/repositories/documentation/ and linked from each repository detail record.
