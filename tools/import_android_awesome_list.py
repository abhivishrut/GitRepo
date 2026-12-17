from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from datetime import datetime, timezone
import importlib.util, json, re, time, sys

ROOT=Path(__file__).resolve().parents[1]
API=ROOT/"api"/"v1"
SOURCE=ROOT/"research-source"/"category-library-sources"/"android-awesome-source.json"
DETAILS=API/"repositories"/"details"
NOW=datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00","Z")
UA="Git1API-Android-Library-Catalogue/1.0"
SOURCE_URL="https://github.com/quangpl/awesome-android-dev"

spec=importlib.util.spec_from_file_location("category_importer",ROOT/"tools"/"import_category_repositories.py")
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

SECTION_MAP={
    "Kotlin":"android-kotlin-ecosystem",
    "Kotlin Coroutines":"android-async-reactive",
    "UI and Jetpack Compose":"android-ui-compose",
    "Architecture":"android-architecture",
    "Dependency Injection":"android-dependency-injection",
    "Networking":"android-networking",
    "Asynchronous and Reactive":"android-async-reactive",
    "Data and Persistence":"android-data-persistence",
    "Image Loading":"android-image-loading",
    "Navigation":"android-navigation",
    "Testing":"android-testing",
    "Build and Tooling":"android-build-tooling",
    "Debugging and Profiling":"android-debugging",
    "CI/CD and Distribution":"android-cicd",
    "Analytics and Crash Reporting":"android-analytics",
    "Sample Open-Source Apps":"android-reference-apps",
    "Kotlin Multiplatform and Cross-Platform":"android-kmp",
    "Serialization":"android-serialization",
    "Tools and Utilities":"android-utilities",
}

def save(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

def get_repo(full):
    url="https://api.github.com/repos/"+full
    req=Request(url,headers={"User-Agent":UA,"Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28"})
    with urlopen(req,timeout=25) as r:
        return json.loads(r.read().decode("utf-8"))

def main():
    if not SOURCE.exists():
        raise SystemExit("Missing curated Android source manifest.")
    source=json.loads(SOURCE.read_text(encoding="utf-8-sig"))
    existing={}
    for p in DETAILS.glob("*.json"):
        try:
            d=json.loads(p.read_text(encoding="utf-8-sig")).get("data",{})
            if d.get("fullName"): existing[d["fullName"].lower()]=p
        except Exception:
            pass

    added=0
    linked=0
    errors=[]
    rows=source["repositories"]
    for i,row in enumerate(rows,1):
        full=row["fullName"]
        section=row["section"]
        subcat="subcat-android-development-"+SECTION_MAP.get(section,"android-utilities")
        key=full.lower()
        if key in existing:
            path=existing[key]
            obj=json.loads(path.read_text(encoding="utf-8-sig"))
            data=obj["data"]
            if data.get("categoryId")!="cat-android-development":
                extras=data.setdefault("additionalCategoryIds",[])
                if "cat-android-development" not in extras:
                    extras.append("cat-android-development")
            ids=data.setdefault("subcategoryIds",[])
            if subcat not in ids: ids.append(subcat)
            data["androidAwesomeListSource"]={
                "sourceRepository":SOURCE_URL,
                "sourceReadmeUrl":source["sourceReadmeUrl"],
                "section":section,
                "listedName":row["name"],
                "listedDescription":row["description"],
                "checkedAt":NOW
            }
            refs=data.setdefault("sourceReferences",[])
            if not any(x.get("url")==source["sourceReadmeUrl"] for x in refs):
                refs.append({"type":"Curated Android library list","url":source["sourceReadmeUrl"],"checkedAt":NOW})
            save(path,obj)
            linked+=1
            continue

        try:
            item=get_repo(full)
            obj=module.build_detail(item,"android-development","awesome-android-dev:"+section,source["sourceReadmeUrl"])
            data=obj["data"]
            data["subcategoryIds"]=[subcat]
            data["androidAwesomeListSource"]={
                "sourceRepository":SOURCE_URL,
                "sourceReadmeUrl":source["sourceReadmeUrl"],
                "section":section,
                "listedName":row["name"],
                "listedDescription":row["description"],
                "checkedAt":NOW
            }
            data["editorial"]["categorySelectionReason"]=(
                "Included as a source-curated Android ecosystem entry from the Awesome Android Development list. "
                "The source list classifies it under "+section+". This is not a Git1 Repo of the Day award."
            )
            if not data.get("shortDescription") or data["shortDescription"]=="No GitHub description is available.":
                data["shortDescription"]=row["description"] or data["shortDescription"]
            refs=data.setdefault("sourceReferences",[])
            refs.append({"type":"Curated Android library list","url":source["sourceReadmeUrl"],"checkedAt":NOW})
            path=DETAILS/(data["slug"]+".json")
            if path.exists():
                path=DETAILS/(data["slug"]+"-"+re.sub(r"[^a-z0-9]+","-",data["owner"]["name"].lower()).strip("-")+".json")
            save(path,obj)
            existing[key]=path
            added+=1
        except HTTPError as e:
            errors.append({"fullName":full,"section":section,"error":"HTTP "+str(e.code)})
        except Exception as e:
            errors.append({"fullName":full,"section":section,"error":str(e)})
        if i%10==0:
            print(f"Processed {i}/{len(rows)} source entries; added={added}, linked={linked}, errors={len(errors)}",flush=True)
        time.sleep(0.25)

    # Preserve the source snapshot and import report.
    report={
        "sourceRepository":SOURCE_URL,
        "sourceLicense":"MIT",
        "sourceReadmeUrl":source["sourceReadmeUrl"],
        "sourceEntryCount":len(rows),
        "newRepositoryDetailsAdded":added,
        "existingRepositoryDetailsLinked":linked,
        "errors":errors,
        "checkedAt":NOW,
        "classificationNote":"The upstream source groups entries by Android development workflow; Git1 uses those source sections as subcategory assignments. This is source attribution, not individual Git1 editorial endorsement."
    }
    save(ROOT/"research-source"/"android-library-import-report.json",report)
    print("ANDROID_AWESOME_LIST_IMPORT_COMPLETE")
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
