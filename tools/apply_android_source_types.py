from pathlib import Path
from datetime import datetime, timezone
import json

ROOT = Path(__file__).resolve().parents[1]
DETAILS = ROOT / "api" / "v1" / "repositories" / "details"
SRC = ROOT / "research-source" / "category-library-sources" / "android-awesome-source.json"

TYPES = {
    "Kotlin/kotlinx.coroutines": "library",
    "google/accompanist": "library", "coil-kt/coil": "library", "JetBrains/compose-multiplatform": "framework",
    "skydoves/landscapist": "library", "airbnb/lottie-android": "library", "airbnb/Showkase": "library", "chrisbanes/haze": "library",
    "slackhq/circuit": "framework", "cashapp/molecule": "library",
    "google/dagger": "framework", "InsertKoinIO/koin": "library", "InsertKoinIO/koin-annotations": "library",
    "apollographql/apollo-kotlin": "library", "ktorio/ktor": "framework", "square/okhttp": "library", "square/retrofit": "library", "Foso/Ktorfit": "library",
    "ReactiveX/RxAndroid": "library", "ReactiveX/RxJava": "library",
    "objectbox/objectbox-java": "library", "realm/realm-kotlin": "library", "cashapp/sqldelight": "library",
    "facebook/fresco": "library", "bumptech/glide": "library", "raamcosta/compose-destinations": "library", "adrielcafe/voyager": "library",
    "junit-team/junit5": "framework", "mobile-dev-inc/Maestro": "cli-tool", "mockk/mockk": "library", "robolectric/robolectric": "framework", "cashapp/turbine": "library",
    "google/ksp": "cli-tool", "diffplug/spotless": "cli-tool", "detekt/detekt": "cli-tool", "runningcode/gradle-doctor": "cli-tool",
    "ChuckerTeam/chucker": "library", "facebook/flipper": "cli-tool", "square/leakcanary": "library",
    "fastlane/fastlane": "cli-tool", "actions/setup-java": "cli-tool", "Triple-T/gradle-play-publisher": "cli-tool",
    "getsentry/sentry-java": "library", "DataDog/dd-sdk-android": "library",
    "DroidKaigi/conference-app-2025": "application", "android/nowinandroid": "application", "skydoves/pokedex-compose": "application", "android/sunflower": "application", "chrisbanes/tivi": "application",
    "russhwolf/multiplatform-settings": "library",
    "Kotlin/kotlinx.serialization": "library", "square/moshi": "library", "google/gson": "library", "square/wire": "library",
    "Genymobile/scrcpy": "cli-tool", "sqlitebrowser/sqlitebrowser": "cli-tool", "JakeWharton/pidcat": "cli-tool",
    "JetBrains/kotlin": "framework", "android/compose-samples": "application"
}


def main():
    if not SRC.exists():
        raise SystemExit("Missing Android Awesome source manifest.")
    rows = json.loads(SRC.read_text(encoding="utf-8-sig")).get("repositories", [])
    source_names = {str(row.get("fullName", "")).lower() for row in rows}
    lookup = {}
    for path in DETAILS.glob("*.json"):
        try:
            obj = json.loads(path.read_text(encoding="utf-8-sig"))
            data = obj.get("data", {})
            full = str(data.get("fullName", "")).lower()
            if full:
                lookup[full] = (path, obj, data)
        except Exception:
            continue

    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    updated = 0
    missing = []
    for full, kind in TYPES.items():
        hit = lookup.get(full.lower())
        if not hit:
            missing.append(full)
            continue
        path, obj, data = hit
        data["repositoryType"] = kind
        data.setdefault("repositoryClassification", {}).update({
            "type": kind,
            "source": "Android-specific curated source section",
            "sourceUrl": "https://github.com/quangpl/awesome-android-dev",
            "reviewStatus": "source-list classification"
        })
        tags = data.setdefault("tags", [])
        tag = "android-" + kind
        if tag not in tags:
            tags.append(tag)
        obj["generatedAt"] = now
        path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        updated += 1

    print(json.dumps({
        "sourceManifestRepositories": len(source_names),
        "typeMappings": len(TYPES),
        "updated": updated,
        "missing": missing
    }, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
