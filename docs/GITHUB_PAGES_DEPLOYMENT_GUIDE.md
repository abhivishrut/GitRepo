# GitHub Pages Deployment Guide

1. Create a Git repository for Git1API.
2. Commit the complete project folder, including api/, schemas/, docs/ and tools/.
3. In GitHub repository Settings, open Pages.
4. Select the deployment source (branch/folder or a GitHub Actions workflow).
5. Deploy the repository root so the api/v1 directory is available at the domain root.
6. Confirm these resources load over HTTPS:
   - /api/v1/app/home.json
   - /api/v1/repositories/index.json
   - /api/v1/categories/index.json
   - /api/v1/search/index.json
7. Update the Android base URL to the published HTTPS origin.
8. Revalidate links and confirm JSON content types.

Do not include GITHUB_TOKEN or any private credential in a public repository. For an API hosted at a subpath, include that subpath in the Android base URL and keep internal resource paths consistent.

After a new publication, commit both the detail JSON and regenerated indexes in the same deployment change. Check caching/revalidation behavior for index files.
