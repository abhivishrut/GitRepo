# Free & Public APIs Directory

- Source repository: public-apis/public-apis
- Source README: https://github.com/public-apis/public-apis/blob/master/README.md
- Contributor rules: https://github.com/public-apis/public-apis/blob/master/CONTRIBUTING.md
- Imported API entries: 2701
- Source categories: 51
- Imported at: 2026-12-17T14:04:43Z

The source project says contributions should have full free access or at least a free tier. Some APIs require API keys or OAuth; free-tier limits, provider pricing, quotas and terms can change. Git1 marks the records as source-curated and does not independently certify each provider's current price.

Each API detail record includes API name, description, source category, provider/documentation URL, Auth source value and normalized authentication type, HTTPS support, CORS support, optional Postman collection, source row number, source links, general integration checklist and explicit notes when provider-specific endpoint details are not in the source row.

The source table does not contain endpoint paths, HTTP methods, request parameters, response schemas, SDK versions or provider-specific install guides. Those fields are left empty/not specified rather than fabricated. Follow the linked provider documentation.

## API paths
- /api/v1/public-apis/index.json – main index, categories and page references.
- /api/v1/public-apis/pages/page-NNN.json – paginated API summaries.
- /api/v1/public-apis/categories/{category-slug}.json – source category catalogue.
- /api/v1/public-apis/details/{api-slug}.json – full record for one API.
- /api/v1/public-apis/search-index.json – client-side search index.
- /api/v1/public-apis/source-documentation.json – captured README, contributor guide and license text.

## Authentication and browser notes
- none: source table says No.
- api-key: source table says apiKey.
- oauth: source table says OAuth.
- user-agent-header and x-mashape-key-header: source specifies that header.
- unknown: source field was not recognized.
HTTPS/CORS values are copied from the directory. CORS No generally means browser JavaScript cannot call the provider directly; use a controlled backend proxy where appropriate. Native Android/Java clients do not enforce browser CORS but must respect provider terms and security requirements.

## Attribution and terms
The source directory is MIT-licensed. That license does not extend to API providers, logos, API data or services. Respect each provider's terms of service, privacy, attribution, branding and rate limits.
