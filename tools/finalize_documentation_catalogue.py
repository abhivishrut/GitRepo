from pathlib import Path
from datetime import datetime, timezone
import json, re, subprocess, sys

ROOT=Path(__file__).resolve().parents[1]
API=ROOT/"api"/"v1"
NOW=datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00","Z")

def load(p): return json.loads(p.read_text(encoding="utf-8-sig"))
def save(p,d):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def env(data,pagination=None,metadata=None):
    return {"apiVersion":"1.0.0","success":True,"generatedAt":NOW,"data":data,
            "pagination":pagination,"metadata":metadata or {}}

def main():
    detail_dir=API/"repositories"/"details"
    doc_dir=API/"repositories"/"documentation"
    repo_details=[]
    doc_summaries=[]
    for p in sorted(detail_dir.glob("*.json")):
        obj=load(p); d=obj.get("data",{})
        if d.get("id"): repo_details.append((d,p))
    for p in sorted(doc_dir.glob("*.json")):
        if p.name == "index.json":
            continue
        obj=load(p)
        # Convert documentation JSON into the same versioned envelope used by other API resources.
        if "apiVersion" not in obj:
            obj=env(obj)
            save(p,obj)
        d=obj.get("data",{})
        repo_id=d.get("repositoryId")
        repo=next((x for x,_ in repo_details if x.get("id")==repo_id),None)
        doc_summaries.append({
          "repositoryId":repo_id,
          "fullName":d.get("fullName"),
          "slug":d.get("slug"),
          "readmeAvailable":d.get("readmeAvailable",False),
          "readmePath":d.get("readme",{}).get("path"),
          "readmeUrl":d.get("readme",{}).get("url"),
          "additionalDocumentCount":len(d.get("additionalDocuments",[])),
          "sectionCount":len(d.get("sections",[])),
          "codeExampleCount":len(d.get("codeExamples",[])),
          "detailPath":"/api/v1/repositories/details/"+(repo.get("slug")+".json" if repo else ""),
          "documentationPath":"/api/v1/repositories/documentation/"+p.name,
          "checkedAt":d.get("checkedAt")
        })
    page_size=100
    pages=[]
    for start in range(0,len(doc_summaries),page_size):
        page_no=start//page_size+1
        filename=f"page-{page_no:03}.json"
        rows=doc_summaries[start:start+page_size]
        save(doc_dir/"pages"/filename,env({"repositories":rows},{
          "currentPage":page_no,"pageSize":page_size,"totalRecords":len(doc_summaries),
          "totalPages":(len(doc_summaries)+page_size-1)//page_size,
          "hasNextPage":start+page_size<len(doc_summaries),"hasPreviousPage":page_no>1,
          "nextPagePath":f"/api/v1/repositories/documentation/pages/page-{page_no+1:03}.json" if start+page_size<len(doc_summaries) else None,
          "previousPagePath":f"/api/v1/repositories/documentation/pages/page-{page_no-1:03}.json" if page_no>1 else None
        }))
        pages.append({"page":page_no,"path":"/api/v1/repositories/documentation/pages/"+filename,"count":len(rows)})
    readmes=sum(1 for x in doc_summaries if x["readmeAvailable"])
    save(doc_dir/"index.json",env({
      "totalRepositories":len(doc_summaries),"readmeAvailable":readmes,
      "readmeMissingOrUnavailable":len(doc_summaries)-readmes,
      "additionalDocumentsFetched":sum(x["additionalDocumentCount"] for x in doc_summaries),
      "codeExamplesExtracted":sum(x["codeExampleCount"] for x in doc_summaries),
      "pages":pages,"repositories":doc_summaries
    }))

    # Public APIs source category index.
    pub=API/"public-apis"
    cat_files=[p for p in sorted((pub/"categories").glob("*.json")) if p.name!="index.json"]
    public_cats=[]
    for p in cat_files:
        d=load(p)["data"]
        public_cats.append({"id":d["id"],"slug":d["slug"],"name":d["name"],"apiCount":d["apiCount"],
          "path":"/api/v1/public-apis/categories/"+p.name})
    save(pub/"categories"/"index.json",env({"categories":public_cats,"totalCategories":len(public_cats),
      "parentCategoryId":"cat-free-public-apis","sourceRepository":"public-apis/public-apis"}))

    # Keep top-level category summary compact: actual API IDs live in public-apis/index.json.
    root_cat_path=API/"categories"/"free-public-apis.json"
    if root_cat_path.exists():
        root_cat=load(root_cat_path); c=root_cat["data"]
        c.pop("apiIds",None)
        c["apiCount"]=load(pub/"index.json")["data"]["totalApis"]
        c["subcategoryIds"]=["public-api-category-"+x["slug"] for x in public_cats]
        c["collectionPath"]="/api/v1/public-apis/index.json"
        root_cat["generatedAt"]=NOW
        save(root_cat_path,root_cat)
        cat_index=load(API/"categories"/"index.json")
        cats=cat_index["data"].get("categories",[])
        cats=[c if x.get("id")=="cat-free-public-apis" else x for x in cats]
        if not any(x.get("id")=="cat-free-public-apis" for x in cats): cats.append(c)
        cat_index["data"]["categories"]=cats
        cat_index["data"]["totalCategories"]=len(cats)
        cat_index["generatedAt"]=NOW
        save(API/"categories"/"index.json",cat_index)

    # Dedicated category-collection bridge for the existing Explore screen.
    free_collection=env({"collectionId":"free-public-apis","title":"Free & Public APIs",
      "description":"Community-curated API directory, separate from GitHub repository/library discovery.",
      "categoryId":"cat-free-public-apis","apiDirectoryPath":"/api/v1/public-apis/index.json",
      "apiCategoryIndexPath":"/api/v1/public-apis/categories/index.json",
      "apiCount":load(pub/"index.json")["data"]["totalApis"],
      "selectionType":"source-directory-import","sourceRepository":"public-apis/public-apis"})
    save(API/"repositories"/"collections"/"free-public-apis.json",free_collection)
    collection_index_path=API/"repositories"/"collections"/"index.json"
    if collection_index_path.exists():
        col=load(collection_index_path)
        rows=col["data"].get("collections",[])
        rows=[x for x in rows if x.get("categoryId")!="cat-free-public-apis"]
        rows.append({"categoryId":"cat-free-public-apis","name":"Free & Public APIs",
          "path":"/api/v1/repositories/collections/free-public-apis.json",
          "apiDirectoryPath":"/api/v1/public-apis/index.json","repositoryCount":0,
          "apiCount":free_collection["data"]["apiCount"]})
        col["data"]["collections"]=rows
        col["data"]["totalCollections"]=len(rows)
        col["generatedAt"]=NOW
        save(collection_index_path,col)

    # Unified lightweight search records for repository records, public APIs and Trendshift-only repositories.
    prior_global_path=API/"search"/"global-index.json"
    prior_global=load(prior_global_path) if prior_global_path.exists() else {"data":{"items":[]}}
    prior_trendshift={str(x.get("fullName","")).lower():x for x in prior_global.get("data",{}).get("items",[])
      if x.get("entityType")=="trendshift-repository" and x.get("fullName")}
    prior_trendshift_by_name={str(x.get("fullName","")).lower():x for x in prior_global.get("data",{}).get("items",[])
      if x.get("fullName") and x.get("trendshiftRankingProfilePath")}
    global_items=[]
    curated_full_names={d.get("fullName","").lower() for d,p in repo_details if d.get("fullName")}
    for d,p in repo_details:
        ts=d.get("technicalSpecifications",{})
        item={"entityType":"repository","id":d["id"],"slug":d["slug"],
          "name":d.get("name"),"fullName":d.get("fullName"),
          "description":d.get("shortDescription"),"categoryIds":[d.get("categoryId")]+d.get("additionalCategoryIds",[]),
          "subcategoryIds":d.get("subcategoryIds",[]),"language":ts.get("primaryLanguage"),"tags":d.get("tags",[]),
          "repositoryType":d.get("repositoryType"),
          "searchText":" ".join([d.get("name") or "",d.get("fullName") or "",d.get("shortDescription") or "",
            d.get("editorialSummary") or ""," ".join(d.get("tags",[]))]).lower(),
          "detailPath":"/api/v1/repositories/details/"+p.name}
        ranked=prior_trendshift_by_name.get((d.get("fullName") or "").lower())
        if ranked:
            for key in ("trendshiftRankingProfilePath","trendshiftRankingAppearances","trendshiftRankedTimeframes"):
                if ranked.get(key) is not None: item[key]=ranked[key]
        if d.get("trendshiftRankingProfilePath"):
            item["trendshiftRankingProfilePath"]=d["trendshiftRankingProfilePath"]
            item["trendshiftRankingAppearances"]=d.get("trendshiftRankingAppearances")
            item["trendshiftRankedTimeframes"]=d.get("trendshiftRankedTimeframes",[])
        global_items.append(item)
    # Preserve ranking-only Trendshift entities; repositories already represented in the main catalogue
    # are merged into their curated repository search item above to prevent duplicate results.
    for full_name,item in prior_trendshift.items():
        if full_name not in curated_full_names:
            global_items.append(item)
    pub_index=load(pub/"index.json")["data"]
    for page_meta in pub_index.get("pages",[]):
        page_path=API/page_meta["path"].replace("/api/v1/","")
        if not page_path.exists(): continue
        page=load(page_path)
        for item in page.get("data",{}).get("apis",[]):
            global_items.append({"entityType":"public-api","id":item["id"],"slug":item["slug"],
              "name":item["name"],"fullName":None,"description":item["description"],
              "categoryIds":["cat-free-public-apis"],"apiCategory":item["category"],
              "authentication":item["authentication"],"https":item["https"],"cors":item["cors"],
              "searchText":" ".join([item.get("name") or "",item.get("description") or "",
                item.get("category") or "",item.get("authentication") or ""]).lower(),
              "detailPath":item["detailPath"]})
    save(API/"search"/"global-index.json",env({"items":global_items,"totalRecords":len(global_items),
      "entityTypes":["repository","trendshift-repository","public-api"],"searchMode":"client-side-index",
      "filters":["entityType","category","language","tags","authentication","https","cors"],
      "trendshiftArchivePath":"/api/v1/trendshift-rankings/index.json"},
      {"trendshiftRankingEntitiesPreserved":len([x for x in global_items if x.get("entityType")=="trendshift-repository"]),
       "trendshiftArchivePath":"/api/v1/trendshift-rankings/index.json"}))

    # Repository documentation schema.
    repo_doc_schema={"$schema":"https://json-schema.org/draft/2020-12/schema",
      "$id":"https://git1.invalid/schemas/repository-documentation.schema.json",
      "title":"Git1 upstream repository documentation envelope","type":"object",
      "required":["apiVersion","success","generatedAt","data"],
      "properties":{"apiVersion":{"type":"string"},"success":{"const":True},
        "generatedAt":{"type":"string","format":"date-time"},
        "data":{"type":"object","required":["repositoryId","fullName","readmeAvailable","sections","codeExamples"],
          "properties":{"repositoryId":{"type":"string"},"fullName":{"type":"string"},
            "readmeAvailable":{"type":"boolean"},"readme":{"type":["object","null"]},
            "additionalDocuments":{"type":"array"},"sections":{"type":"array"},
            "codeExamples":{"type":"array"}}}}}
    save(ROOT/"schemas"/"repository-documentation.schema.json",repo_doc_schema)
    public_api_schema={"$schema":"https://json-schema.org/draft/2020-12/schema",
      "$id":"https://git1.invalid/schemas/public-api.schema.json","title":"Git1 public API directory record",
      "type":"object","required":["apiVersion","success","generatedAt","data"],
      "properties":{"apiVersion":{"type":"string"},"success":{"const":True},
        "generatedAt":{"type":"string","format":"date-time"},
        "data":{"type":"object","required":["id","name","description","apiCategory","websiteUrl","authentication","transport","source"],
          "properties":{"id":{"type":"string"},"name":{"type":"string"},"description":{"type":"string"},
            "apiCategory":{"type":"string"},"websiteUrl":{"type":"string","format":"uri"},
            "authentication":{"type":"object"},"transport":{"type":"object"},"integrationGuide":{"type":"object"},
            "source":{"type":"object"}}}}}
    save(ROOT/"schemas"/"public-api.schema.json",public_api_schema)

    # Preserve README files and provider setup docs as source-derived content, with explicit missing states.
    report=load(ROOT/"research-source"/"repository-documentation-import-report.json")
    report["documentationIndexPath"]="/api/v1/repositories/documentation/index.json"
    report["globalSearchIndexPath"]="/api/v1/search/global-index.json"
    report["checkedAt"]=NOW
    save(ROOT/"research-source"/"repository-documentation-import-report.json",report)

    # Update metadata statistics and API information.
    stats_path=API/"metadata"/"data-statistics.json"
    if stats_path.exists():
        stats_obj=load(stats_path); stats=stats_obj["data"] if "data" in stats_obj else stats_obj
        stats["repositoryDocumentationRecords"]=len(doc_summaries)
        stats["repositoryReadmesFetched"]=readmes
        stats["repositoryAdditionalGuideFiles"]=sum(x["additionalDocumentCount"] for x in doc_summaries)
        stats["repositoryCodeExamplesExtracted"]=sum(x["codeExampleCount"] for x in doc_summaries)
        stats["publicApis"]=pub_index.get("totalApis",0)
        stats["publicApiSourceCategories"]=len(public_cats)
        stats_obj["generatedAt"]=NOW
        save(stats_path,stats_obj if "data" in stats_obj else env(stats))
    info_path=API/"metadata"/"api-info.json"
    if info_path.exists():
        info=load(info_path)
        info["data"]["resourceGroups"]=[
          "app","repositories","repository-documentation","categories","taxonomy","search","daily","archive",
          "historical-trending","trendshift-rankings","public-apis","metadata","legal"]
        info["data"]["publicApisBasePath"]="/api/v1/public-apis/"
        info["data"]["repositoryDocumentationBasePath"]="/api/v1/repositories/documentation/"
        info["data"]["trendshiftRankingsBasePath"]="/api/v1/trendshift-rankings/"
        info["generatedAt"]=NOW
        save(info_path,info)

    # Link docs from README and API reference.
    readme_path=ROOT/"README.md"
    readme=readme_path.read_text(encoding="utf-8-sig") if readme_path.exists() else "# Git1API\n"
    if "## Repository documentation enrichment" not in readme:
        readme += "\n\n## Repository documentation enrichment\n\n"
        readme += "- Full upstream README Markdown and fetched guide files: api/v1/repositories/documentation/{repository-slug}.json\n"
        readme += "- Documentation index: api/v1/repositories/documentation/index.json\n"
        readme += "- Repository guide enrichment report: research-source/repository-documentation-import-report.json\n"
        readme += "- Structured fields on each repository detail include whyThisRepository, usageGuideFromUpstream, installationGuideFromUpstream, configurationGuideFromUpstream, featuresFromUpstream, troubleshootingFromUpstream, codeExamplesFromUpstream, contributionGuideFromUpstream and securityInformationFromUpstream.\n"
    if "## Free & Public APIs Directory" not in readme:
        readme += "\n\n## Free & Public APIs Directory\n\n"
        readme += "- All source entries: api/v1/public-apis/index.json\n"
        readme += "- API detail records: api/v1/public-apis/details/{api-slug}.json\n"
        readme += "- Source categories: api/v1/public-apis/categories/index.json\n"
        readme += "- Original README, contributor guide and source license: api/v1/public-apis/source-documentation.json\n"
        readme += "- Directory guide: docs/FREE_PUBLIC_APIS_DIRECTORY.md\n"
    readme_path.write_text(readme,encoding="utf-8")

    api_doc=ROOT/"docs"/"API_DOCUMENTATION.md"
    text=api_doc.read_text(encoding="utf-8-sig") if api_doc.exists() else "# API Documentation\n"
    if "## Upstream repository documentation" not in text:
        text += "\n\n## Upstream repository documentation\n\n"
        text += "- Documentation index: repositories/documentation/index.json\n"
        text += "- Individual docs: repositories/documentation/{repository-slug}.json\n"
        text += "- Documentation JSON stores the fetched full README Markdown, all detected Markdown heading sections, code blocks, and additional guide files where available.\n"
        text += "- Repository detail records link to their documentation resource and expose structured installation, usage, configuration, feature, troubleshooting, contribution, security and code-example sections when present in upstream files.\n"
    if "## Free & Public APIs directory" not in text:
        text += "\n\n## Free & Public APIs directory\n\n"
        text += "- Main index: public-apis/index.json\n"
        text += "- Paginated summaries: public-apis/pages/page-NNN.json\n"
        text += "- Category index: public-apis/categories/index.json\n"
        text += "- Category detail: public-apis/categories/{category-slug}.json\n"
        text += "- API detail: public-apis/details/{api-slug}.json\n"
        text += "- Captured source documents: public-apis/source-documentation.json\n"
        text += "- Source table fields include API, Description, Auth, HTTPS, CORS and optional Postman collection link. Provider-specific endpoint methods, parameters and response schemas are not in this directory table.\n"
    api_doc.write_text(text,encoding="utf-8")

    android=ROOT/"docs"/"ANDROID_INTEGRATION_GUIDE.md"
    text=android.read_text(encoding="utf-8-sig") if android.exists() else "# Android Integration Guide\n"
    if "## Reading full repository guides" not in text:
        text += "\n\n## Reading full repository guides\n\n"
        text += "Load repositories/documentation/index.json, then fetch the documentationPath for a repository. This resource uses a standard API envelope; the data object contains readme.content, additionalDocuments, sections and codeExamples. Repository detail JSON has extracted installation, usage, configuration, feature, troubleshooting and contribution sections where those headings were found upstream.\n"
    if "## Free & Public APIs directory" not in text:
        text += "\n\n## Free & Public APIs directory\n\n"
        text += "Load public-apis/index.json and public-apis/categories/index.json. Each category path returns an API list; each API detailPath returns authentication source value, normalized auth type, HTTPS and CORS indicators, provider documentation URL, optional Postman link, source provenance and general integration checks. Filter by authentication, HTTPS and CORS locally. Check the provider docs for exact endpoints, request parameters and schemas; the source directory does not include those details.\n"
    android.write_text(text,encoding="utf-8")

    print("Documentation records:",len(doc_summaries),"README fetched:",readmes)
    print("Public APIs:",pub_index.get("totalApis"),"source categories:",len(public_cats))
    print("Global search entities:",len(global_items))
    print("Documentation schemas created.")

if __name__=="__main__":
    main()



