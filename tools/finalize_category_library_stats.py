from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
import json

ROOT=Path(__file__).resolve().parents[1]
API=ROOT/"api"/"v1"
NOW=datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00","Z")

def load(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))
def save(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

# Read full repository detail catalogue and calculate category/type metrics.
details=[]
for p in sorted((API/"repositories"/"details").glob("*.json")):
    obj=load(p); d=obj.get("data",{})
    if d.get("id"): details.append(d)
names={str(d.get("fullName","")).lower() for d in details if d.get("fullName")}
global_search=load(API/"search"/"global-index.json")["data"]
search_types=Counter(x.get("entityType") for x in global_search.get("items",[]))

root_categories=load(API/"categories"/"index.json")["data"].get("categories",[])
by_category={}
for c in root_categories:
    if c.get("id")=="cat-free-public-apis": continue
    cid=c["id"]
    members=[d for d in details if d.get("categoryId")==cid or cid in d.get("additionalCategoryIds",[])]
    types=Counter(d.get("repositoryType","application") for d in members)
    by_category[cid]={
        "repositoryCount":len(members),
        "libraryCount":types.get("library",0),
        "frameworkCount":types.get("framework",0),
        "toolCount":types.get("cli-tool",0),
        "applicationCount":types.get("application",0),
        "learningResourceCount":types.get("learning-resource",0),
        "subcategoryCount":c.get("subcategoryCount",len(c.get("subcategoryIds",[]))),
    }

all_types=Counter(d.get("repositoryType","application") for d in details)
sub_index=load(API/"categories"/"subcategories"/"index.json")["data"]
docs_index=load(API/"repositories"/"documentation"/"index.json")["data"]
api_index=load(API/"public-apis"/"index.json")["data"]
trend_index=load(API/"trendshift-rankings"/"index.json")["data"]
trend_repo_index=load(API/"trendshift-rankings"/"repositories"/"index.json")["data"]

trend_names=set()
for page_meta in trend_repo_index.get("pages",[]):
    rel=page_meta["path"].replace("/api/v1/","")
    page=load(API/rel)["data"]
    for item in page.get("repositories",[]):
        if item.get("fullName"): trend_names.add(item["fullName"].lower())
trend_overlap=len(names & trend_names)
trend_only=len(trend_names - names)

android_source={}
p=ROOT/"research-source"/"android-library-expansion-report.json"
if p.exists(): android_source=load(p)
category_search={}
p=ROOT/"research-source"/"category-library-search-import-report.json"
if p.exists(): category_search=load(p)

# Recalculate README section coverage across all current repo details.
installation=usage=features=configuration=troubleshooting=0
for d in details:
    install=d.get("installationGuideFromUpstream",{})
    if install.get("sections"): installation+=1
    if d.get("usageGuideFromUpstream"): usage+=1
    if d.get("featuresFromUpstream",{}).get("sections"): features+=1
    if d.get("configurationGuideFromUpstream",{}).get("sections"): configuration+=1
    if d.get("troubleshootingFromUpstream",{}).get("sections"): troubleshooting+=1

# Update aggregate statistics without discarding the historical archive metrics.
stats_path=API/"metadata"/"data-statistics.json"
stats_obj=load(stats_path)
s=stats_obj["data"]
s.update({
    "repositories":len(details),
    "categories":len(root_categories),
    "rootCategories":len(root_categories),
    "categorySubcategories":sub_index.get("totalSubcategories",0),
    "repositoryDocumentationRecords":docs_index.get("totalRepositories",0),
    "repositoryReadmesFetched":docs_index.get("readmeAvailable",0),
    "repositoryReadmesMissing":docs_index.get("readmeMissingOrUnavailable",0),
    "repositoryAdditionalGuideFiles":docs_index.get("additionalDocumentsFetched",0),
    "repositoryCodeExamplesExtracted":docs_index.get("codeExamplesExtracted",0),
    "repositoriesWithInstallationSections":installation,
    "repositoriesWithUsageSections":usage,
    "repositoriesWithFeatureSections":features,
    "repositoriesWithConfigurationSections":configuration,
    "repositoriesWithTroubleshootingSections":troubleshooting,
    "publicApis":api_index.get("totalApis",0),
    "publicApiSourceCategories":api_index.get("totalSourceCategories",0),
    "libraryCatalogueRepositories":len(details),
    "libraryTypeCounts":{
        "libraries":all_types.get("library",0),
        "frameworks":all_types.get("framework",0),
        "tools":all_types.get("cli-tool",0),
        "applications":all_types.get("application",0),
        "learningResources":all_types.get("learning-resource",0),
    },
    "categoryBreakdown":by_category,
    "localRepositorySearchRecords":load(API/"search"/"index.json")["data"].get("totalRecords",0),
    "globalSearchEntities":global_search.get("totalRecords",0),
    "globalSearchEntityTypes":dict(search_types),
    "trendshiftRankedRepositories":trend_index["summary"].get("uniqueRepositories",0),
    "trendshiftRankingEntries":trend_index["summary"].get("rankingEntriesAcrossAllTimeframesAndFilters",0),
    "trendshiftValidRepositoryAppearances":trend_index["summary"].get("validRepositoryAppearances",0),
    "trendshiftRankingPeriodFiles":trend_index["summary"].get("periodFiles",0),
    "trendshiftDailyPeriodCount":trend_index["coverage"]["daily"]["periodCount"],
    "trendshiftWeeklyPeriodCount":trend_index["coverage"]["weekly"]["periodCount"],
    "trendshiftMonthlyPeriodCount":trend_index["coverage"]["monthly"]["periodCount"],
    "trendshiftYearlyPeriodCount":trend_index["coverage"]["yearly"]["periodCount"],
    "trendshiftAiMachineLearningCandidates":trend_index["summary"].get("aiMachineLearningKeywordCandidates",0),
    "trendshiftSourceFilesImported":trend_index["summary"].get("sourceFilesImported",0),
    "trendshiftExistingCatalogueOverlap":trend_overlap,
    "trendshiftArchiveOnlyRepositories":trend_only,
    "trendshiftUnresolvedEntries":trend_index["summary"].get("unresolvedRenamedRepositoryEntries",0),
    "androidEssentialLibrariesSourceRepositories":android_source.get("sourceUniqueRepositories",0),
    "androidEssentialLibrariesNewDetailsAdded":android_source.get("newAndroidDetailsAdded",0),
    "androidEssentialLibrariesExistingRecordsLinked":android_source.get("existingAndroidDetailsLinked",0),
    "androidEssentialLibrariesSourceMarkedArchived":android_source.get("sourceMarkedArchivedCount",0),
    "androidxArtifactFamilies":android_source.get("androidxModulesListed",0),
    "categoryLibrarySearchQueries":category_search.get("queryCount",0),
    "categoryLibrarySearchErrors":len(category_search.get("errors",[])),
    "categoryLibrarySearchNewDetailsAdded":category_search.get("totalNewRepositoryDetails",0),
    "categoryLibrarySearchExistingLinks":category_search.get("totalExistingLinks",0),
})
stats_obj["generatedAt"]=NOW
save(stats_path,stats_obj)

# Preserve attribution and scope details in API metadata/config.
info_path=API/"metadata"/"api-info.json"
info=load(info_path)
groups=info["data"].setdefault("resourceGroups",[])
for group in ["category-library-catalogue","category-subcategories"]:
    if group not in groups: groups.append(group)
info["data"]["categoryLibraryCatalogueBasePath"]="/api/v1/repositories/"
info["data"]["categorySubcategoriesBasePath"]="/api/v1/categories/subcategories/"
info["generatedAt"]=NOW
save(info_path,info)

config_path=API/"app"/"config.json"
config=load(config_path); data=config["data"]
flags=data.setdefault("featureFlags",{})
flags["expandedLibraryCatalogue"]=True
flags["categorySubcategories"]=True
flags["androidEssentialLibraries"]=True
flags["androidxJetpackModules"]=True
sources=data.setdefault("dataSources",{})
sources["categoryLibraries"]="GitHub public Search API topic discovery across 40 topic queries, plus source-attributed curated Android libraries and official AndroidX artifact families. Topic/source membership is not endorsement or compatibility certification."
save(config_path,config)

# Fix the Android source provenance text in the catalogue report and add measured source coverage.
doc_path=ROOT/"docs"/"CATEGORY_LIBRARY_CATALOGUE.md"
text=doc_path.read_text(encoding="utf-8-sig")
text=text.replace(
    "The Android category combines GitHub android, android-library, jetpack-compose and android-architecture topic searches with a curated Android development source list. The curated README and MIT license are kept under research-source/category-library-sources/awesome-android-dev/.",
    "The Android category combines five GitHub topic searches (android-library, jetpack-compose, android-architecture, kotlin-multiplatform and android-security), the quangpl/awesome-android-dev curated list, and 173 unique GitHub repositories parsed from prateekcode/AndroidEssentialLibraries (23 entries were marked archived by that source). The MIT license applies to the AndroidEssentialLibraries directory only, not the linked projects. Source manifests and README/LICENSE copies are retained under research-source/category-library-sources/. AndroidX is represented as one androidx/androidx monorepo record with 19 official Jetpack artifact families listed separately; those artifacts are not individual GitHub repositories."
)
text=text.replace(
    "The Android curated list supplies its source section labels and descriptions, preserved as attribution. Two utility entries were added with partial metadata after the public GitHub API rate limit was reached; unavailable stats, language, licence and maintenance fields remain null.",
    "AndroidEssentialLibraries source-list entries preserve the original section, listed name, description and source-marked archive flag. Some source-list-only entries do not have a separate GitHub Search API metrics snapshot, so unavailable stars, forks, primary language or license remain null rather than being guessed. All 3,574 repository detail records were included in the README enrichment pass; 3,392 README files were fetched and 182 remain unavailable or failed. The GitHub topic discovery ran 40 queries with no query errors, adding 2,749 new detail records and linking 933 existing records."
)
append="""

## AndroidX / Jetpack artifact families

The AndroidX monorepo record at repositories/details/androidx-androidx.json lists the 19 official artifact families (Compose, Material 3, Activity, Fragment, Lifecycle, Navigation, Room, DataStore, WorkManager, Paging, CameraX, Media3, Biometric, Window, Browser, Benchmark, Test and ConstraintLayout). These are grouped as artifacts/modules, not represented as separate repositories. Check the official Android developer documentation and current release notes before selecting a dependency.

## Discovery-source interpretation

GitHub topic results are ranked by the GitHub Search API's stars sort and were fetched one page per topic query. This produces a broad discovery catalogue, not a complete census of every package or a recommendation ranking. The minimum-star threshold was 25 for Android-specific topic searches and 100 for the other category searches. Archived repositories from the Android curated list are retained with source-attribution flags; verify current upstream maintenance status before use.
"""
if "## AndroidX / Jetpack artifact families" not in text:
    text += append
doc_path.write_text(text,encoding="utf-8")

# Record the final measured counts in a compact source report.
final_report={
  "generatedAt":NOW,
  "repositoryDetails":len(details),
  "rootCategories":len(root_categories),
  "subcategories":sub_index.get("totalSubcategories",0),
  "localSearchRecords":load(API/"search"/"index.json")["data"].get("totalRecords",0),
  "globalSearchEntities":global_search.get("totalRecords",0),
  "globalSearchEntityTypes":dict(search_types),
  "readmeFetched":docs_index.get("readmeAvailable",0),
  "readmeUnavailable":docs_index.get("readmeMissingOrUnavailable",0),
  "additionalDocumentsFetched":docs_index.get("additionalDocumentsFetched",0),
  "codeExamplesExtracted":docs_index.get("codeExamplesExtracted",0),
  "trendshiftRepositoryOverlap":trend_overlap,
  "trendshiftArchiveOnlyRepositories":trend_only,
  "categoryBreakdown":by_category,
  "androidEssentialLibraries":android_source,
  "categoryLibrarySearch":{"queryCount":category_search.get("queryCount"),
    "newDetails":category_search.get("totalNewRepositoryDetails"),
    "existingLinks":category_search.get("totalExistingLinks"),
    "errors":len(category_search.get("errors",[]))},
}
save(ROOT/"research-source"/"final-category-library-catalogue-report.json",final_report)
print("FINAL CATEGORY/LIBRARY STATISTICS RECONCILED")
print(json.dumps({k:v for k,v in final_report.items() if k not in ("categoryBreakdown","androidEssentialLibraries")},ensure_ascii=False,indent=2))
print("Android category:",json.dumps(by_category.get("cat-android-development"),ensure_ascii=False))
print("Trendshift overlap:",trend_overlap,"archive only:",trend_only)
