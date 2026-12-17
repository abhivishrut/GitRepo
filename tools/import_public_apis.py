from pathlib import Path
from urllib.parse import urlparse, quote
from datetime import datetime, timezone
import hashlib, html, json, re, unicodedata

ROOT=Path(__file__).resolve().parents[1]
API=ROOT/"api"/"v1"
SRC=ROOT/"research-source"/"public-apis"
README=SRC/"README.md"
CONTRIBUTING=SRC/"CONTRIBUTING.md"
LICENSE=SRC/"LICENSE"
NOW=datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00","Z")
SOURCE_REPO="public-apis/public-apis"
SOURCE_URL="https://github.com/"+SOURCE_REPO
SOURCE_README_URL=SOURCE_URL+"/blob/master/README.md"
SOURCE_CONTRIBUTING_URL=SOURCE_URL+"/blob/master/CONTRIBUTING.md"

def slugify(value):
    value=unicodedata.normalize("NFKD",str(value)).encode("ascii","ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+","-",value).strip("-") or "unnamed"

def save(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

def envelope(data,pagination=None,metadata=None):
    return {"apiVersion":"1.0.0","success":True,"generatedAt":NOW,"data":data,
            "pagination":pagination,"metadata":metadata or {}}

def strip_markup(value):
    value=html.unescape(value or "")
    value=re.sub(r"<[^>]+>","",value)
    value=value.replace("\\|","|").strip()
    return value

def parse_markdown_cell(cell):
    cell=cell.strip()
    match=re.search(r"\[([^\]]+)\]\((https?://[^)]+)\)",cell)
    if not match:
        return strip_markup(cell),None
    return strip_markup(match.group(1)),match.group(2).strip()

def normalize_auth(value):
    raw=strip_markup(value).strip().strip(chr(96)).strip()
    low=raw.lower()
    mapping={"no":"none","oauth":"oauth","apikey":"api-key","user-agent":"user-agent-header",
             "x-mashape-key":"x-mashape-key-header"}
    return mapping.get(low,"unknown")

def normalize_bool(value):
    value=strip_markup(value).strip().strip(chr(96)).strip().lower()
    if value=="yes": return True
    if value=="no": return False
    return None

def main():
    readme=README.read_text(encoding="utf-8-sig")
    contributing=CONTRIBUTING.read_text(encoding="utf-8-sig")
    license_text=LICENSE.read_text(encoding="utf-8-sig")
    lines=readme.splitlines()
    rows=[]
    categories={}
    current=None
    for line_no,line in enumerate(lines,1):
        heading=re.match(r"^###\s+(.+?)\s*$",line)
        if heading:
            current=heading.group(1).strip()
            if current not in ("APILayer APIs","MCP Servers"):
                categories.setdefault(current,[])
            else:
                current=None
            continue
        if current is None or not line.lstrip().startswith("|"):
            continue
        cells=[x.strip() for x in line.strip().strip("|").split("|")]
        if len(cells)<5:
            continue
        if cells[0].lower()=="api" or (cells[0] and set(cells[0]) <= set("-:")):
            continue
        name,api_url=parse_markdown_cell(cells[0])
        if not api_url:
            continue
        description=strip_markup(cells[1]) if len(cells)>1 else ""
        auth_raw=strip_markup(cells[2]).strip() if len(cells)>2 else "Unknown"
        https_raw=strip_markup(cells[3]).strip() if len(cells)>3 else "Unknown"
        cors_raw=strip_markup(cells[4]).strip() if len(cells)>4 else "Unknown"
        postman_url=None
        if len(cells)>5:
            _,postman_url=parse_markdown_cell(cells[5])
        category_slug=slugify(current)
        host=urlparse(api_url).hostname or ""
        digest=hashlib.sha1((current+"|"+name+"|"+api_url).encode("utf-8")).hexdigest()[:10]
        api_slug=f"{category_slug}-{slugify(name)}-{digest}"
        auth_type=normalize_auth(auth_raw)
        record={
            "apiVersion":"1.0.0","success":True,"generatedAt":NOW,
            "data":{
                "id":"public-api-"+digest,
                "slug":api_slug,
                "name":name,
                "displayName":name,
                "description":description,
                "fullDescription":description,
                "apiCategory":current,
                "apiCategorySlug":category_slug,
                "parentCategoryId":"cat-free-public-apis",
                "repositoryType":"public-http-api",
                "websiteUrl":api_url,
                "documentationUrl":api_url,
                "apiHost":host,
                "authentication":{
                    "sourceValue":auth_raw,
                    "type":auth_type,
                    "required":auth_type!="none" if auth_type!="unknown" else None,
                    "notes":{
                        "none":"The source directory marks this API as requiring no authentication.",
                        "api-key":"The source directory marks this API as requiring an API key. Obtain credentials and check the provider's current free tier and limits.",
                        "oauth":"The source directory marks this API as using OAuth. Follow the provider's OAuth documentation.",
                        "user-agent-header":"The source directory indicates that a User-Agent header is required.",
                        "x-mashape-key-header":"The source directory indicates that an X-Mashape-Key header is required.",
                        "unknown":"The authentication requirement was not recognized from the source row; verify the provider documentation."
                    }.get(auth_type)
                },
                "transport":{
                    "httpsSourceValue":https_raw,
                    "httpsSupported":normalize_bool(https_raw),
                    "corsSourceValue":cors_raw,
                    "corsSupported":normalize_bool(cors_raw),
                    "corsExplanation":"CORS determines whether browsers can call this API directly. A CORS value of No generally requires a server-side proxy/backend for browser clients; mobile/native clients are not governed by browser CORS."
                },
                "postmanCollectionUrl":postman_url,
                "availability":{
                    "sourceDirectory":"public-apis/public-apis",
                    "sourcePolicy":"The source CONTRIBUTING guide says submissions should have full free access or at least a free tier.",
                    "classification":"free-access-or-free-tier-according-to-source-curation",
                    "independentlyPriceVerified":False,
                    "note":"A source listing is not a guarantee that every endpoint, quota, feature or future plan remains free. Verify current provider pricing, terms, rate limits and data policy."
                },
                "whyThisApi":{
                    "summary":"Included in the community-curated Public APIs directory under "+current+".",
                    "reason":"The source directory groups this API in the "+current+" category and records its published description, authentication, HTTPS and CORS attributes.",
                    "editorialStatus":"source-derived; not an independent Git1 endorsement"
                },
                "useCases":{
                    "sourceDescription":description,
                    "categoryContext":"Explore this API when a developer project needs a service in the "+current+" domain.",
                    "specificUseCases":"Not separately specified in the directory row; consult the provider's documentation before selecting implementation requirements."
                },
                "integrationGuide":{
                    "type":"HTTP API",
                    "installation":"No package installation command is provided by the directory entry. Integrate the provider's HTTP API using the SDK or HTTP client documented by the provider, if available.",
                    "steps":[
                        "Open the provider documentation linked in websiteUrl/documentationUrl.",
                        "Identify the base URL, endpoint path, HTTP method, required parameters and response schema.",
                        "Check the authentication field. Obtain and securely store a credential if the API requires one.",
                        "Check the HTTPS and CORS fields and confirm they meet the target client platform's requirements.",
                        "Review rate limits, pagination, quotas, provider terms and current free-tier restrictions.",
                        "Make a small test request using the provider's documented endpoint and validate the response and error cases."
                    ],
                    "endpointDetails":"Not included in the Public APIs directory table. Do not infer an endpoint path from the homepage URL.",
                    "requestExamples":"The source table does not provide a universal request URL, method, parameters or response schema. Use the provider's own documentation.",
                    "androidIntegration":"For Android, use an HTTP client such as OkHttp or Retrofit, call the documented endpoint asynchronously, keep API keys out of source code where feasible, and handle timeouts, HTTP errors and rate limits.",
                    "browserIntegration":"For browser clients, check corsSupported. When false, route requests through a controlled backend instead of calling directly from browser JavaScript."
                },
                "technicalDetails":{
                    "apiProtocol":"HTTP/HTTPS API as listed in the source directory",
                    "baseUrl":None,"endpoints":[],"httpMethods":[],"requestParameters":[],
                    "responseSchema":None,"sdkLibraries":[],"rateLimits":None,
                    "versioning":None,"webhooks":None,"pagination":None,"availabilitySla":None
                },
                "images":{
                    "faviconUrl":("https://www.google.com/s2/favicons?domain="+quote(host,safe="")+"&sz=128") if host else None,
                    "providerHost":host,
                    "imageSourceType":"third-party favicon lookup; may be unavailable"
                },
                "source":{
                    "repository":SOURCE_REPO,"repositoryUrl":SOURCE_URL,
                    "readmeUrl":SOURCE_README_URL,"contributingGuideUrl":SOURCE_CONTRIBUTING_URL,
                    "readmeLine":line_no,"rowFormat":"API | Description | Auth | HTTPS | CORS | optional Postman collection",
                    "checkedAt":NOW
                },
                "recordCompleteness":{
                    "sourceFields":["name","description","websiteUrl","authentication.sourceValue","transport.httpsSourceValue","transport.corsSourceValue"],
                    "providerDocumentationFetched":False,"providerEndpointDetailsVerified":False,
                    "integrationGuideNature":"source-constrained general steps; provider-specific instructions are not in the source row"
                },
                "dataRevision":1
            }
        }
        rows.append(record)
        categories[current].append(record)

    seen=set()
    duplicates=[]
    for record in rows:
        key=record["data"]["websiteUrl"].lower()
        if key in seen:
            duplicates.append({"name":record["data"]["name"],"url":record["data"]["websiteUrl"],
                               "category":record["data"]["apiCategory"]})
        seen.add(key)

    root=API/"public-apis"
    detail_dir=root/"details"
    category_dir=root/"categories"
    detail_dir.mkdir(parents=True,exist_ok=True)
    category_dir.mkdir(parents=True,exist_ok=True)
    summaries=[]
    auth_counts={}
    for record in rows:
        d=record["data"]
        save(detail_dir/(d["slug"]+".json"),record)
        summaries.append({
            "id":d["id"],"slug":d["slug"],"name":d["name"],"description":d["description"],
            "category":d["apiCategory"],"categorySlug":d["apiCategorySlug"],
            "authentication":d["authentication"]["type"],
            "authenticationSourceValue":d["authentication"]["sourceValue"],
            "https":d["transport"]["httpsSupported"],"cors":d["transport"]["corsSupported"],
            "websiteUrl":d["websiteUrl"],"postmanCollectionUrl":d["postmanCollectionUrl"],
            "faviconUrl":d["images"]["faviconUrl"],
            "detailPath":"/api/v1/public-apis/details/"+d["slug"]+".json"
        })
        auth=d["authentication"]["type"]
        auth_counts[auth]=auth_counts.get(auth,0)+1

    category_summaries=[]
    for category,records in categories.items():
        if not records: continue
        cat_slug=slugify(category)
        cat_rows=[]
        for record in records:
            d=record["data"]
            cat_rows.append({
                "id":d["id"],"slug":d["slug"],"name":d["name"],"description":d["description"],
                "authentication":d["authentication"]["type"],"authenticationSourceValue":d["authentication"]["sourceValue"],
                "https":d["transport"]["httpsSupported"],"cors":d["transport"]["corsSupported"],
                "websiteUrl":d["websiteUrl"],"postmanCollectionUrl":d["postmanCollectionUrl"],
                "faviconUrl":d["images"]["faviconUrl"],
                "detailPath":"/api/v1/public-apis/details/"+d["slug"]+".json"
            })
        save(category_dir/(cat_slug+".json"),envelope({
            "id":"public-api-category-"+cat_slug,"slug":cat_slug,"name":category,
            "parentCategoryId":"cat-free-public-apis",
            "description":"Public APIs listed in the Public APIs community directory under the "+category+" category.",
            "sourceCategoryName":category,"sourceCategoryOrder":len(category_summaries)+1,
            "apiIds":[r["data"]["id"] for r in records],"apis":cat_rows,"apiCount":len(records),
            "sourceRepository":SOURCE_REPO,"sourceReadmeUrl":SOURCE_README_URL,"checkedAt":NOW
        }))
        category_summaries.append({"id":"public-api-category-"+cat_slug,"slug":cat_slug,"name":category,
          "apiCount":len(records),"path":"/api/v1/public-apis/categories/"+cat_slug+".json"})

    page_size=250
    pages=[]
    for start in range(0,len(summaries),page_size):
        page_no=start//page_size+1
        page_name=f"page-{page_no:03}.json"
        page_rows=summaries[start:start+page_size]
        save(root/"pages"/page_name,envelope({"apis":page_rows},{
            "currentPage":page_no,"pageSize":page_size,"totalRecords":len(summaries),
            "totalPages":(len(summaries)+page_size-1)//page_size,
            "hasNextPage":start+page_size<len(summaries),"hasPreviousPage":page_no>1,
            "nextPagePath":f"/api/v1/public-apis/pages/page-{page_no+1:03}.json" if start+page_size<len(summaries) else None,
            "previousPagePath":f"/api/v1/public-apis/pages/page-{page_no-1:03}.json" if page_no>1 else None
        }))
        pages.append({"page":page_no,"path":"/api/v1/public-apis/pages/"+page_name,"count":len(page_rows)})

    save(root/"index.json",envelope({
        "name":"Public APIs Directory",
        "description":"A community-curated directory of public APIs with source-listed authentication, HTTPS and CORS attributes.",
        "parentCategoryId":"cat-free-public-apis","totalApis":len(summaries),
        "totalSourceCategories":len(category_summaries),"sourceRowsParsed":len(rows),
        "duplicateWebsiteRows":len(duplicates),"duplicateWebsiteExamples":duplicates[:100],
        "authenticationCounts":auth_counts,"categories":category_summaries,"pages":pages,
        "sourceRepository":SOURCE_REPO,"sourceRepositoryUrl":SOURCE_URL,
        "sourceReadmeUrl":SOURCE_README_URL,"sourceContributingUrl":SOURCE_CONTRIBUTING_URL,
        "checkedAt":NOW,
        "freeAccessPolicy":"Source CONTRIBUTING guide requires a free API or at least a free tier; per-provider restrictions and current pricing have not been independently rechecked."
    }))

    save(root/"source-documentation.json",envelope({
        "sourceRepository":{"name":SOURCE_REPO,"url":SOURCE_URL,"defaultBranch":"master",
          "sourceReadmeSha":"ba10ac5c9f9236e8e9d2c13d8962bb2c636edc90",
          "sourceContributingSha":"a8181acab01ac58ca80f3ef807b99fd5ec5e6e9d",
          "sourceReadmeUrl":SOURCE_README_URL,"sourceContributingUrl":SOURCE_CONTRIBUTING_URL,
          "sourceLicenseUrl":SOURCE_URL+"/blob/master/LICENSE"},
        "readmeMarkdown":readme,"contributingGuideMarkdown":contributing,"licenseText":license_text,
        "sourceNotes":[
          "The Public APIs directory is manually community curated.",
          "Its contribution guide requests free access or at least a free tier.",
          "Its API rows define API name, description, Auth, HTTPS, CORS and optionally a Postman collection.",
          "The source guide states that CORS No means browser-side direct calls may not work and server-side use/proxy may be required.",
          "MCP Servers are a separate non-HTTP directory section and are not imported as REST APIs.",
          "Source fields are preserved; provider-specific API endpoints and schemas are not stated in the source table."
        ],
        "retrievedAt":NOW
    }))

    category={
      "id":"cat-free-public-apis","name":"Free & Public APIs","slug":"free-public-apis",
      "description":"Community-curated public APIs from public-apis/public-apis, with authentication, HTTPS, CORS and source documentation details.",
      "iconName":"plug","displayColor":"#0284C7","gradient":None,"parentId":None,
      "subcategoryIds":["public-api-category-"+x["slug"] for x in category_summaries],
      "repositoryIds":[],"repositoryCount":0,"apiIds":[r["data"]["id"] for r in rows],
      "apiCount":len(rows),"displayOrder":21,"isVisible":True,
      "contentType":"public-api-directory","sourceRepository":SOURCE_REPO,
      "sourceReadmeUrl":SOURCE_README_URL,"collectionPath":"/api/v1/public-apis/index.json"
    }
    save(API/"categories"/"free-public-apis.json",envelope(category))
    cat_index_path=API/"categories"/"index.json"
    if cat_index_path.exists():
        ci=json.loads(cat_index_path.read_text(encoding="utf-8-sig"))
        cdata=ci.get("data",{})
        all_cats=cdata.get("categories",[])
        if not any(x.get("id")=="cat-free-public-apis" for x in all_cats): all_cats.append(category)
        else: all_cats=[category if x.get("id")=="cat-free-public-apis" else x for x in all_cats]
        cdata["categories"]=all_cats
        cdata["totalCategories"]=len(all_cats)
        ci["generatedAt"]=NOW
        save(cat_index_path,ci)

    save(root/"search-index.json",envelope({
        "items":summaries,"totalRecords":len(summaries),"searchMode":"client-side-index",
        "searchableFields":["name","description","category","authentication","websiteUrl"]
    }))

    home_path=API/"app"/"home.json"
    if home_path.exists():
        home=json.loads(home_path.read_text(encoding="utf-8-sig"))
        data=home["data"]
        data["freePublicApis"]={"title":"Free & Public APIs",
          "description":"Browse community-curated APIs by category, authentication, HTTPS and CORS support.",
          "indexPath":"/api/v1/public-apis/index.json","categoryId":"cat-free-public-apis",
          "totalApis":len(summaries),"totalCategories":len(category_summaries)}
        sections=data.setdefault("sections",[])
        sections=[x for x in sections if x.get("id")!="free-public-apis"]
        sections.append({"id":"free-public-apis","title":"Free & Public APIs",
          "description":"Explore APIs grouped by source categories.","visible":True,
          "collectionPath":"/api/v1/public-apis/index.json"})
        data["sections"]=sections
        home["generatedAt"]=NOW
        save(home_path,home)
    nav_path=API/"app"/"navigation.json"
    if nav_path.exists():
        nav=json.loads(nav_path.read_text(encoding="utf-8-sig"))
        items=nav["data"].setdefault("items",[])
        items=[x for x in items if x.get("id")!="free-public-apis"]
        items.append({"id":"free-public-apis","title":"Free APIs","icon":"plug",
          "path":"/api/v1/public-apis/index.json","order":6})
        nav["data"]["items"]=items
        nav["generatedAt"]=NOW
        save(nav_path,nav)
    config_path=API/"app"/"config.json"
    if config_path.exists():
        config=json.loads(config_path.read_text(encoding="utf-8-sig"))
        flags=config["data"].setdefault("featureFlags",{})
        flags["freePublicApisDirectory"]=True
        flags["publicApiCategoryFilters"]=True
        flags["publicApiAuthenticationFilters"]=True
        flags["publicApiCorsFilters"]=True
        config["generatedAt"]=NOW
        save(config_path,config)

    attribution_path=API/"legal"/"attributions.json"
    if attribution_path.exists():
        attr=json.loads(attribution_path.read_text(encoding="utf-8-sig"))
        entries=attr["data"].setdefault("items",[])
        entry={"name":SOURCE_REPO,"repositoryUrl":SOURCE_URL,"license":"MIT",
          "licenseUrl":SOURCE_URL+"/blob/master/LICENSE","sourceType":"community-curated API directory",
          "note":"MIT license applies to the directory source project. It does not grant rights over the listed API services, logos, data or provider websites; each provider's terms apply."}
        if not any(x.get("name")==SOURCE_REPO for x in entries): entries.append(entry)
        attr["generatedAt"]=NOW
        save(attribution_path,attr)

    docs=ROOT/"docs"/"FREE_PUBLIC_APIS_DIRECTORY.md"
    docs.parent.mkdir(parents=True,exist_ok=True)
    docs.write_text(
        "# Free & Public APIs Directory\n\n"
        f"- Source repository: {SOURCE_REPO}\n"
        f"- Source README: {SOURCE_README_URL}\n"
        f"- Contributor rules: {SOURCE_CONTRIBUTING_URL}\n"
        f"- Imported API entries: {len(summaries)}\n"
        f"- Source categories: {len(category_summaries)}\n"
        f"- Imported at: {NOW}\n\n"
        "The source project says contributions should have full free access or at least a free tier. Some APIs require API keys or OAuth; free-tier limits, provider pricing, quotas and terms can change. Git1 marks the records as source-curated and does not independently certify each provider's current price.\n\n"
        "Each API detail record includes API name, description, source category, provider/documentation URL, Auth source value and normalized authentication type, HTTPS support, CORS support, optional Postman collection, source row number, source links, general integration checklist and explicit notes when provider-specific endpoint details are not in the source row.\n\n"
        "The source table does not contain endpoint paths, HTTP methods, request parameters, response schemas, SDK versions or provider-specific install guides. Those fields are left empty/not specified rather than fabricated. Follow the linked provider documentation.\n\n"
        "## API paths\n"
        "- /api/v1/public-apis/index.json – main index, categories and page references.\n"
        "- /api/v1/public-apis/pages/page-NNN.json – paginated API summaries.\n"
        "- /api/v1/public-apis/categories/{category-slug}.json – source category catalogue.\n"
        "- /api/v1/public-apis/details/{api-slug}.json – full record for one API.\n"
        "- /api/v1/public-apis/search-index.json – client-side search index.\n"
        "- /api/v1/public-apis/source-documentation.json – captured README, contributor guide and license text.\n\n"
        "## Authentication and browser notes\n"
        "- none: source table says No.\n- api-key: source table says apiKey.\n- oauth: source table says OAuth.\n- user-agent-header and x-mashape-key-header: source specifies that header.\n- unknown: source field was not recognized.\n"
        "HTTPS/CORS values are copied from the directory. CORS No generally means browser JavaScript cannot call the provider directly; use a controlled backend proxy where appropriate. Native Android/Java clients do not enforce browser CORS but must respect provider terms and security requirements.\n\n"
        "## Attribution and terms\n"
        "The source directory is MIT-licensed. That license does not extend to API providers, logos, API data or services. Respect each provider's terms of service, privacy, attribution, branding and rate limits.\n",
        encoding="utf-8")
    print("Public APIs imported:",len(rows))
    print("Source categories:",len(category_summaries))
    print("Authentication counts:",json.dumps(auth_counts,ensure_ascii=False))
    print("Duplicates by URL across category rows:",len(duplicates))
    print("Detail directory:",detail_dir)

if __name__=="__main__":
    main()
