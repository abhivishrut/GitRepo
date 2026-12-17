import json
from pathlib import Path
from copy import deepcopy
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
DETAILS = ROOT / "api" / "v1" / "repositories" / "details"
NOW = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")

# Each pair contains the canonical API path and the duplicate path for the same
# GitHub full_name. Keep the canonical slug URL stable for clients.
PAIRS = [
    ("junit-team-junit-framework.json", "junit-team-junit-framework-junit-team.json"),
    ("lysine-dev-okhttp.json", "lysine-dev-okhttp-lysine-dev.json"),
    ("meta-flipper.json", "meta-flipper-meta.json"),
    ("meta-fresco.json", "meta-fresco-meta.json"),
    ("sqldelight-sqldelight.json", "sqldelight-sqldelight-sqldelight.json"),
]

def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def nonempty(value):
    return value is not None and value != "" and value != [] and value != {}

def merge_value(base, incoming):
    if isinstance(base, dict) and isinstance(incoming, dict):
        result = deepcopy(base)
        for key, value in incoming.items():
            if key not in result or not nonempty(result[key]):
                result[key] = deepcopy(value)
            elif isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = merge_value(result[key], value)
            elif isinstance(result[key], list) and isinstance(value, list):
                seen = {json.dumps(x, sort_keys=True, ensure_ascii=False) for x in result[key]}
                for item in value:
                    marker = json.dumps(item, sort_keys=True, ensure_ascii=False)
                    if marker not in seen:
                        result[key].append(deepcopy(item))
                        seen.add(marker)
        return result
    if isinstance(base, list) and isinstance(incoming, list):
        result = deepcopy(base)
        seen = {json.dumps(x, sort_keys=True, ensure_ascii=False) for x in result}
        for item in incoming:
            marker = json.dumps(item, sort_keys=True, ensure_ascii=False)
            if marker not in seen:
                result.append(deepcopy(item))
                seen.add(marker)
        return result
    return deepcopy(base) if nonempty(base) else deepcopy(incoming)

merged_rows = []
for canonical_name, duplicate_name in PAIRS:
    canonical_path = DETAILS / canonical_name
    duplicate_path = DETAILS / duplicate_name
    if not canonical_path.exists() or not duplicate_path.exists():
        raise SystemExit(f"Missing expected duplicate pair: {canonical_name} / {duplicate_name}")

    canonical = load(canonical_path)
    duplicate = load(duplicate_path)
    left = canonical.get("data", {})
    right = duplicate.get("data", {})
    if left.get("id") != right.get("id") or left.get("fullName", "").lower() != right.get("fullName", "").lower():
        raise SystemExit(f"Refusing to merge mismatched records: {canonical_name} / {duplicate_name}")

    merged = merge_value(left, right)
    left_stats = left.get("githubStatistics", {})
    right_stats = right.get("githubStatistics", {})
    left_checked = left_stats.get("checkedAt") or ""
    right_checked = right_stats.get("checkedAt") or ""
    if right_checked > left_checked:
        merged["githubStatistics"] = deepcopy(right_stats)
        merged["dataVerificationDate"] = right.get("dataVerificationDate") or right_checked
    else:
        merged["githubStatistics"] = deepcopy(left_stats)

    # Preserve exact stable route expected by category/search/API clients.
    merged["detailPath"] = "/api/v1/repositories/details/" + canonical_name
    canonical["data"] = merged
    canonical["generatedAt"] = NOW
    save(canonical_path, canonical)
    duplicate_path.unlink()

    merged_rows.append({
        "id": merged.get("id"),
        "fullName": merged.get("fullName"),
        "kept": canonical_name,
        "removed": duplicate_name,
        "githubMetricsCheckedAt": merged.get("githubStatistics", {}).get("checkedAt")
    })

report = {
    "generatedAt": NOW,
    "duplicatePairsMerged": len(merged_rows),
    "canonicalRecords": merged_rows,
    "note": "Duplicate detail files were merged into stable slug paths; latest GitHub metrics are preserved by checkedAt."
}
save(ROOT / "research-source" / "duplicate-repository-cleanup-report.json", report)
print(json.dumps(report, ensure_ascii=False, indent=2))
