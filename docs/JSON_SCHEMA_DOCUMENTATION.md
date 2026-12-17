# JSON Schema Documentation

Schemas use JSON Schema Draft 2020-12:
- common.schema.json: common API envelope.
- repository.schema.json: repository detail record.
- daily-edition.schema.json: daily edition and featured selection.
- category.schema.json: category metadata.
- app-config.schema.json: remote app configuration.
- search.schema.json: client-side search index.

The built-in validator checks JSON syntax, envelope fields, repository IDs, slug format, category references and published daily edition rules. Generic JSON Schema validation can additionally be run in CI with the jsonschema Python package installed.
