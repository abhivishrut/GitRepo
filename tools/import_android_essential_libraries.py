from pathlib import Path
from datetime import datetime, timezone
import importlib.util, json, re, sys

ROOT=Path(__file__).resolve().parents[1]
API=ROOT/"api"/"v1"
DETAILS=API/"repositories"/"details"
SOURCE=ROOT/"research-source"/"category-library-sources"/"android-essential-libraries"/"README.md"
MANIFEST=ROOT/"research-source"/"category-library-sources"/"android-essential-libraries.json"
NOW=datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00","Z")
SOURCE_URL="https://github.com/prateekcode/AndroidEssentialLibraries/blob/main/README.md"

spec=importlib.util.spec_from_file_location("git1_category_importer",ROOT/"tools"/"import_category_repositories.py")
module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)

SECTION_MAP={
"Alert":"android-ui-compose","App Rating":"android-ui-compose","Avatars":"android-ui-compose",
"Bottom Navigation":"android-ui-compose","Bottom Sheet":"android-ui-compose","Buttons":"android-ui-compose",
"Cards":"android-ui-compose","Chart":"android-ui-compose","Custom Views":"android-ui-compose",
"Dialog":"android-ui-compose","Expandable Views":"android-ui-compose","Indicators":"android-ui-compose",
"Lock View":"android-security","Menu":"android-ui-compose","Navigation View":"android-ui-compose",
"Onboarding & Spotlight":"android-ui-compose","Pickers":"android-ui-compose","Progress Bar":"android-ui-compose",
"Rating":"android-ui-compose","RecyclerView":"android-ui-compose","Search":"android-ui-compose",
"SeekBar":"android-ui-compose","Shimmer Effect":"android-ui-compose","Spinners":"android-ui-compose",
"Story View":"android-ui-compose","Switch":"android-ui-compose","Tab Layout":"android-ui-compose",
"TextView":"android-ui-compose","Timeline View":"android-ui-compose","Tooltips":"android-ui-compose",
"ViewPager":"android-ui-compose","Welcome Screens":"android-ui-compose","Animations":"android-ui-compose",
"Document Scanner":"android-image-loading","Downloader":"android-image-loading",
"Image Compression":"android-image-loading","Image Loading":"android-image-loading",
"Image Viewer":"android-image-loading","PDF":"android-image-loading","Video Player":"android-image-loading",
"Dependency Injection":"android-dependency-injection","Jetpack Compose":"android-ui-compose",
"Logger":"android-debugging","Network":"android-networking","Permissions":"android-security",
"Miscellaneous":"android-utilities"
}

COMPONENTS=[
{"name":"Jetpack Compose","artifact":"androidx.compose.*","purpose":"Declarative native UI toolkit.","documentationUrl":"https://developer.android.com/jetpack/compose"},
{"name":"Material 3","artifact":"androidx.compose.material3","purpose":"Material Design 3 components for Compose.","documentationUrl":"https://developer.android.com/develop/ui/compose/designsystems/material3"},
{"name":"AppCompat","artifact":"androidx.appcompat:appcompat","purpose":"Backward-compatible Android UI APIs.","documentationUrl":"https://developer.android.com/jetpack/androidx/releases/appcompat"},
{"name":"Activity","artifact":"androidx.activity","purpose":"Activity APIs and integration with Compose.","documentationUrl":"https://developer.android.com/jetpack/androidx/releases/activity"},
{"name":"Fragment","artifact":"androidx.fragment:fragment","purpose":"Modular UI screens hosted by activities.","documentationUrl":"https://developer.android.com/jetpack/androidx/releases/fragment"},
{"name":"Lifecycle","artifact":"androidx.lifecycle","purpose":"Lifecycle-aware components and ViewModel APIs.","documentationUrl":"https://developer.android.com/topic/libraries/architecture/lifecycle"},
{"name":"Navigation","artifact":"androidx.navigation","purpose":"App navigation, back stack and deep links.","documentationUrl":"https://developer.android.com/guide/navigation"},
{"name":"Room","artifact":"androidx.room:room-runtime","purpose":"SQLite object mapping and database persistence.","documentationUrl":"https://developer.android.com/training/data-storage/room"},
{"name":"DataStore","artifact":"androidx.datastore:datastore","purpose":"Asynchronous key-value and typed data storage.","documentationUrl":"https://developer.android.com/topic/libraries/architecture/datastore"},
{"name":"WorkManager","artifact":"androidx.work:work-runtime","purpose":"Deferrable, constraint-based background work.","documentationUrl":"https://developer.android.com/topic/libraries/architecture/workmanager"},
{"name":"Paging","artifact":"androidx.paging:paging-runtime","purpose":"Load and present large datasets incrementally.","documentationUrl":"https://developer.android.com/topic/libraries/architecture/paging"},
{"name":"CameraX","artifact":"androidx.camera:camera-camera2","purpose":"Camera app development with lifecycle-aware use cases.","documentationUrl":"https://developer.android.com/training/camerax"},
{"name":"Media3","artifact":"androidx.media3:media3-exoplayer","purpose":"Modern media playback and session APIs.","documentationUrl":"https://developer.android.com/media/media3"},
{"name":"Biometric","artifact":"androidx.biometric:biometric","purpose":"Biometric authentication APIs.","documentationUrl":"https://developer.android.com/identity/sign-in/biometric-auth"},
{"name":"Window","artifact":"androidx.window:window","purpose":"Foldable and adaptive window information.","documentationUrl":"https://developer.android.com/jetpack/androidx/releases/window"},
{"name":"Browser","artifact":"androidx.browser:browser","purpose":"Custom Tabs and browser integration.","documentationUrl":"https://developer.android.com/jetpack/androidx/releases/browser"},
{"name":"Benchmark","artifact":"androidx.benchmark","purpose":"Macrobenchmark and microbenchmark tooling.","documentationUrl":"https://developer.android.com/topic/performance/benchmarking/benchmarking-overview"},
{"name":"Test","artifact":"androidx.test","purpose":"Android instrumentation and UI testing libraries.","documentationUrl":"https://developer.android.com/training/testing"},
{"name":"ConstraintLayout","artifact":"androidx.constraintlayout:constraintlayout","purpose":"Flexible Android View layouts and MotionLayout.","documentationUrl":"https://developer.android.com/develop/ui/views/layout/constraint-layout"}
]

def load(p): return json.loads(p.read_text(encoding="utf-8-sig"))
def save(p,o):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

def parse_source():
    rows=[]; section="Miscellaneous"
    rx=re.compile(r"^-\s+\*\*\[([^\]]+)\]\((https://github\.com/[^)]+)\)\*\*\s*(?:\x60(archived)\x60\s*)?:\s*(.*)$")
    for line in SOURCE.read_text(encoding="utf-8-sig").splitlines():
        m=re.match(r"^###\s+(.+?)\s*$",line)
        if m:
            section=m.group(1).strip()
            continue
        m=rx.match(line.strip())
        if not m: continue
        name,url,archived,desc=m.groups()
        full=url.split("github.com/",1)[1].strip("/")
        if full.endswith(".git"): full=full[:-4]
        rows.append({"name":name,"fullName":full,"url":"https://github.com/"+full,
                     "description":desc.strip(),"sourceSection":section,"sourceArchived":bool(archived)})
    merged={}
    for row in rows:
        key=row["fullName"].lower()
        if key not in merged:
            merged[key]={**row,"sourceSections":[row["sourceSection"]]}
        else:
            prev=merged[key]
            if row["sourceSection"] not in prev["sourceSections"]: prev["sourceSections"].append(row["sourceSection"])
            if row["sourceArchived"]: prev["sourceArchived"]=True
            if len(row["description"])>len(prev.get("description","")): prev["description"]=row["description"]
    return rows,list(merged.values())

def get_existing():
    found={}
    for p in DETAILS.glob("*.json"):
        try:
            d=load(p).get("data",{})
            if d.get("fullName"): found[d["fullName"].lower()]=p
        except Exception: pass
    return found

def attach(data,row):
    cid="cat-android-development"
    if data.get("categoryId")!=cid:
        ids=data.setdefault("additionalCategoryIds",[])
        if cid not in ids: ids.append(cid)
    subids=data.setdefault("subcategoryIds",[])
    for section in row.get("sourceSections",[row["sourceSection"]]):
        sub="subcat-android-development-"+SECTION_MAP.get(section,"android-utilities")
        if sub not in subids: subids.append(sub)
    data["repositoryType"]="library"
    tags=data.setdefault("tags",[])
    for tag in ["android","android-library","android-essential-libraries"]:
        if tag not in tags: tags.append(tag)
    data["androidEssentialLibrariesSource"]={
        "sourceRepository":"https://github.com/prateekcode/AndroidEssentialLibraries",
        "sourceReadmeUrl":SOURCE_URL,"listedName":row["name"],"listedDescription":row["description"],
        "sections":row.get("sourceSections",[row["sourceSection"]]),
        "sourceMarkedArchived":bool(row["sourceArchived"]),"checkedAt":NOW}
    data.setdefault("repositoryClassification",{}).update({
        "type":"library","source":"AndroidEssentialLibraries curated directory",
        "sourceUrl":"https://github.com/prateekcode/AndroidEssentialLibraries",
        "reviewStatus":"source-list classification; check upstream repository before adoption"})
    if row.get("description") and (not data.get("shortDescription") or data.get("shortDescription")=="No GitHub description is available."):
        data["shortDescription"]=row["description"]; data["fullDescription"]=row["description"]
    if row["sourceArchived"]:
        data.setdefault("technicalSpecifications",{})["archived"]=True
        data.setdefault("maintenance",{}).update({"archived":True,"status":"archived",
            "statusSource":"AndroidEssentialLibraries source list, checked November 2026"})
    refs=data.setdefault("sourceReferences",[])
    if not any(x.get("url")==SOURCE_URL for x in refs):
        refs.append({"type":"Curated Android libraries directory","url":SOURCE_URL,"checkedAt":NOW})
    if not any(x.get("url")==row["url"] for x in refs):
        refs.append({"type":"Upstream Android library repository","url":row["url"],"checkedAt":NOW})
    owner=data.get("owner",{}).get("name") or row["fullName"].split("/")[0]
    images=data.setdefault("images",{})
    images.setdefault("ownerAvatarUrl","https://github.com/"+owner+".png?size=128")
    images.setdefault("repositoryPreviewUrl","https://opengraph.githubassets.com/1/"+row["fullName"])
    images.setdefault("repositoryPreviewType","GitHub Open Graph generated image")

def add_androidx(existing):
    full="androidx/androidx"; key=full.lower()
    if key in existing:
        path=existing[key]; obj=load(path); data=obj["data"]
    else:
        item={"full_name":full,"name":"androidx","owner":{"login":"androidx","type":"Organization","avatar_url":"https://github.com/androidx.png"},
          "html_url":"https://github.com/androidx/androidx","homepage":"https://developer.android.com/jetpack",
          "description":"Android Jetpack and AndroidX source repository. It hosts source for many AndroidX libraries and components used to build Android apps.",
          "language":"Kotlin","visibility":"public","archived":False,"fork":False,"stargazers_count":None,
          "forks_count":None,"watchers_count":None,"open_issues_count":None,"pushed_at":None,"created_at":None,
          "updated_at":None,"default_branch":"androidx-main","license":None,
          "topics":["android","androidx","jetpack","android-library","compose","room","navigation","workmanager","camerax","media3"]}
        obj=module.build_detail(item,"android-development","androidx-jetpack-library-catalogue","https://developer.android.com/jetpack")
        data=obj["data"]; data["repositoryType"]="framework"
        path=DETAILS/(data["slug"]+".json")
        if path.exists(): path=DETAILS/(data["slug"]+"-androidx.json")
        existing[key]=path
    data["repositoryType"]="framework"
    data["androidxLibraryModules"]=COMPONENTS
    data["androidxNote"]="The artifacts listed here are AndroidX modules hosted in one monorepo; they are not separate GitHub repositories. Verify current artifact names and release notes before adding dependencies."
    subids=data.setdefault("subcategoryIds",[])
    for sub in ["android-ui-compose","android-architecture","android-navigation","android-data-persistence",
                "android-async-reactive","android-image-loading","android-security","android-testing","android-utilities"]:
        sid="subcat-android-development-"+sub
        if sid not in subids: subids.append(sid)
    data.setdefault("sourceReferences",[]).append({"type":"Official Android Jetpack library catalogue",
        "url":"https://developer.android.com/jetpack","checkedAt":NOW})
    data.setdefault("images",{})["repositoryPreviewUrl"]="https://opengraph.githubassets.com/1/androidx/androidx"
    save(path,{"apiVersion":"1.0.0","success":True,"generatedAt":NOW,"data":data,"pagination":None,"metadata":{}})

def main():
    if not SOURCE.exists(): raise SystemExit("Missing Android Essential Libraries README source.")
    source_rows,unique=parse_source()
    existing=get_existing(); added=0; linked=0
    for row in unique:
        key=row["fullName"].lower()
        if key in existing:
            path=existing[key]; obj=load(path); data=obj["data"]; attach(data,row)
            obj["generatedAt"]=NOW; save(path,obj); linked+=1
            continue
        owner=row["fullName"].split("/")[0]
        fake={"full_name":row["fullName"],"name":row["fullName"].split("/")[-1],
          "owner":{"login":owner,"type":"User","avatar_url":"https://github.com/"+owner+".png?size=128"},
          "html_url":row["url"],"homepage":None,"description":row["description"],"language":None,
          "visibility":"public","archived":row["sourceArchived"],"fork":False,
          "stargazers_count":None,"forks_count":None,"watchers_count":None,"open_issues_count":None,
          "pushed_at":None,"created_at":None,"updated_at":None,"default_branch":"main","license":None,
          "topics":["android","android-library"]}
        obj=module.build_detail(fake,"android-development","AndroidEssentialLibraries",SOURCE_URL)
        data=obj["data"]; attach(data,row)
        data["editorial"]["categorySelectionReason"]="Listed in the AndroidEssentialLibraries curated index. This is a source attribution, not a Git1 Repo of the Day award."
        path=DETAILS/(data["slug"]+".json")
        if path.exists():
            import hashlib
            path=DETAILS/(data["slug"]+"-"+hashlib.sha1(key.encode()).hexdigest()[:8]+".json")
        save(path,obj); existing[key]=path; added+=1
    add_androidx(existing)
    manifest={"sourceRepository":"https://github.com/prateekcode/AndroidEssentialLibraries",
      "sourceReadmeUrl":SOURCE_URL,"sourceLicense":"MIT for the directory only",
      "sourceLicenseFile":"research-source/category-library-sources/android-essential-libraries/LICENSE",
      "sourceClaimedEntryCount":174,"parsedLinkRows":len(source_rows),"uniqueGitHubRepositories":len(unique),
      "sourceMarkedArchivedCount":sum(1 for x in unique if x["sourceArchived"]),
      "repositories":unique,"checkedAt":NOW,
      "note":"The MIT license covers the list itself, not the linked projects. Source-marked archived repositories remain listed but are flagged; verify upstream status, maintenance, license and compatibility."}
    save(MANIFEST,manifest)
    report={"generatedAt":NOW,"sourceUniqueRepositories":len(unique),"sourceLinkRows":len(source_rows),
      "newAndroidDetailsAdded":added,"existingAndroidDetailsLinked":linked,
      "sourceMarkedArchivedCount":manifest["sourceMarkedArchivedCount"],
      "androidxMonorepo":"androidx/androidx","androidxModulesListed":len(COMPONENTS),
      "sourceRepository":"https://github.com/prateekcode/AndroidEssentialLibraries"}
    save(ROOT/"research-source"/"android-library-expansion-report.json",report)
    print("ANDROID_LIBRARY_SOURCE_IMPORT_COMPLETE",json.dumps(report,ensure_ascii=False),flush=True)

if __name__=="__main__": main()
