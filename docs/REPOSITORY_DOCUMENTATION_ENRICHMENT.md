# Git1 Repository Documentation Enrichment

Generated at: 2026-12-17T14:12:47Z

## Coverage

- Repository detail records: 3583
- Upstream README files fetched: 3392/3583
- README files still unavailable: 191
- Additional upstream guide/document files fetched: 5404
- Code examples extracted from README and available supporting docs: 30418
- Repositories with installation/setup sections found: 2217
- Repositories with usage/example sections found: 1931
- Repositories with feature/overview sections found: 1550
- Repositories with configuration sections found: 738
- Repositories with troubleshooting/FAQ sections found: 358

## Where the complete content lives

- Detail record: api/v1/repositories/details/{repository-slug}.json
- Complete upstream content: api/v1/repositories/documentation/{repository-slug}.json
- Documentation catalogue and paged navigation: api/v1/repositories/documentation/index.json
- Global search across GitHub repositories and Public APIs: api/v1/search/global-index.json

Each documentation JSON preserves the complete fetched README Markdown content, source URL, default branch, fetched supporting docs, parsed heading sections and code blocks. The linked repository detail additionally exposes extracted sections for purpose/why, installation, usage, use cases, features, configuration, troubleshooting, contribution, security and examples.

## Source integrity and interpretation

The documentation is source-derived, not an independent rewrite of upstream content. Source file paths, URLs, checked timestamps and truncation flags are retained. Installation commands have not been executed in an isolated environment; verify them against the upstream release/version before use. A heading classifier may not recognize every project-specific heading, so the full source Markdown is kept alongside extracted sections.

No README is currently missing from the final import. A missing installation/usage section means the searched README/supporting docs did not contain a heading classified for that topic; it does not prove the repository has no such capability. The full documentation remains available in the stored source Markdown.
