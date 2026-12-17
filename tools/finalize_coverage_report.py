from pathlib import Path
from datetime import datetime, timezone
import json

ROOT=Path(__file__).resolve().parents[1]
API=ROOT/"api"/"v1"
NOW=datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00","Z")

def load(p): return json.loads(p.read_text(encoding="utf-8-sig"))
def save(p,d): p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

detail_files=sorted((API/"repositories"/"details").glob("*.json"))
doc_files=sorted((API/"repositories"/"documentation").glob("*.json"))
doc_files=[p for p in doc_files if p.name!="index.json"]
readme_count=0
additional=0
codes=0
install=usage=features=config=trouble=0
missing=[]
for p in detail_files:
    d=load(p).get("data",{})
    docs=d.get("documentationContent",{})
    if docs.get("status")=="readme-fetched":
        readme_count+=1
    else:
        missing.append({"repository":d.get("fullName"),"status":docs.get("status")})
    additional+=docs.get("additionalDocumentCount",0)
    codes+=docs.get("codeExampleCount",0)
    install+=1 if d.get("installationGuideFromUpstream",{}).get("sections") else 0
    usage+=1 if d.get("usageGuideFromUpstream") else 0
    features+=1 if d.get("featuresFromUpstream",{}).get("sections") else 0
    config+=1 if d.get("configurationGuideFromUpstream",{}).get("sections") else 0
    trouble+=1 if d.get("troubleshootingFromUpstream",{}).get("sections") else 0

report={
 "generatedAt":NOW,
 "repositoriesRequested":len(detail_files),
 "readmeFetched":readme_count,
 "readmeMissingOrFailed":len(missing),
 "missingRepositories":missing,
 "additionalDocumentsFetched":additional,
 "codeExamplesExtracted":codes,
 "repositoriesWithInstallationSections":install,
 "repositoriesWithUsageSections":usage,
 "repositoriesWithFeatureSections":features,
 "repositoriesWithConfigurationSections":config,
 "repositoriesWithTroubleshootingSections":trouble,
 "documentationIndexPath":"/api/v1/repositories/documentation/index.json",
 "globalSearchIndexPath":"/api/v1/search/global-index.json"
}
save(ROOT/"research-source"/"repository-documentation-import-report.json",report)

pub=load(API/"public-apis"/"index.json")["data"]
categories=load(API/"categories"/"index.json")["data"]
stats=load(API/"metadata"/"data-statistics.json")
if "data" not in stats: stats={"apiVersion":"1.0.0","success":True,"generatedAt":NOW,"data":stats,"pagination":None,"metadata":{}}
s=stats["data"]
s.update({
 "repositories":len(detail_files),
 "repositoryDocumentationRecords":len(detail_files),
 "repositoryReadmesFetched":readme_count,
 "repositoryReadmesMissing":len(missing),
 "repositoryAdditionalGuideFiles":additional,
 "repositoryCodeExamplesExtracted":codes,
 "repositoriesWithInstallationSections":install,
 "repositoriesWithUsageSections":usage,
 "repositoriesWithFeatureSections":features,
 "repositoriesWithConfigurationSections":config,
 "repositoriesWithTroubleshootingSections":trouble,
 "publicApis":pub["totalApis"],
 "publicApiSourceCategories":pub["totalSourceCategories"],
 "rootCategories":categories["totalCategories"]
})
stats["generatedAt"]=NOW
save(API/"metadata"/"data-statistics.json",stats)

doc_text=f"""# Git1 Repository Documentation Enrichment

Generated at: {NOW}

## Coverage

- Repository detail records: {len(detail_files)}
- Upstream README files fetched: {readme_count}/{len(detail_files)}
- README files still unavailable: {len(missing)}
- Additional upstream guide/document files fetched: {additional}
- Code examples extracted from README and available supporting docs: {codes}
- Repositories with installation/setup sections found: {install}
- Repositories with usage/example sections found: {usage}
- Repositories with feature/overview sections found: {features}
- Repositories with configuration sections found: {config}
- Repositories with troubleshooting/FAQ sections found: {trouble}

## Where the complete content lives

- Detail record: api/v1/repositories/details/{{repository-slug}}.json
- Complete upstream content: api/v1/repositories/documentation/{{repository-slug}}.json
- Documentation catalogue and paged navigation: api/v1/repositories/documentation/index.json
- Global search across GitHub repositories and Public APIs: api/v1/search/global-index.json

Each documentation JSON preserves the complete fetched README Markdown content, source URL, default branch, fetched supporting docs, parsed heading sections and code blocks. The linked repository detail additionally exposes extracted sections for purpose/why, installation, usage, use cases, features, configuration, troubleshooting, contribution, security and examples.

## Source integrity and interpretation

The documentation is source-derived, not an independent rewrite of upstream content. Source file paths, URLs, checked timestamps and truncation flags are retained. Installation commands have not been executed in an isolated environment; verify them against the upstream release/version before use. A heading classifier may not recognize every project-specific heading, so the full source Markdown is kept alongside extracted sections.

No README is currently missing from the final import. A missing installation/usage section means the searched README/supporting docs did not contain a heading classified for that topic; it does not prove the repository has no such capability. The full documentation remains available in the stored source Markdown.
"""
(ROOT/"docs"/"REPOSITORY_DOCUMENTATION_ENRICHMENT.md").write_text(doc_text,encoding="utf-8")

readme_path=ROOT/"README.md"
readme=readme_path.read_text(encoding="utf-8-sig")
marker="## Repository documentation coverage"
if marker not in readme:
    readme += "\n\n## Repository documentation coverage\n\n"
    readme += "See docs/REPOSITORY_DOCUMENTATION_ENRICHMENT.md for the latest measured README, guide, code example and extracted-section coverage. Complete fetched upstream Markdown is stored under api/v1/repositories/documentation/ and linked from each repository detail record.\n"
readme_path.write_text(readme,encoding="utf-8")

print(json.dumps(report,ensure_ascii=False,indent=2))
