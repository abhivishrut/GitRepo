# Repository Publishing Guide

## Daily editorial workflow
1. Find a public upstream GitHub repository.
2. Verify canonical URL, owner, name, license and archived status.
3. Review README, official documentation, install steps and contribution/security files.
4. Write original Git1 explanations for overview, use cases, benefits and limitations.
5. Record source URLs and checked timestamps.
6. Fill templates/new-repository.json and save the completed record in drafts/.
7. Publish to catalogue with the command below.
8. For a daily edition supply --date YYYY-MM-DD; use --featured for the primary Repo of the Day; use --publish only after review.
9. Run validation and inspect home, daily, archive and category/search indexes.

Example:
    python .\tools\publish_repository.py --file .\drafts\my-repo.json --date 2026-12-17 --featured --publish

## Safeguards
- Never add credentials or private environment values.
- Do not claim a security audit.
- Do not bulk-copy upstream README content.
- Verify commands against the project version.
- Do not replace an existing record without --overwrite; the tool stores a backup.
- Keep drafts outside public api/v1 resources until ready.
