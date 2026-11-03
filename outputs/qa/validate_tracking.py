from __future__ import annotations

import csv
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[2]
CALENDAR = ROOT / "outputs" / "calendar.csv"

REQUIRED_COLUMNS = {
    "asset_id", "utm_link", "utm_source", "utm_medium",
    "utm_campaign", "utm_content", "target_metric",
    "measurement_window_days", "tracking_status",
}


def main() -> int:
    if not CALENDAR.exists():
        print(f"FAIL: missing {CALENDAR}")
        return 1

    with CALENDAR.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    issues: list[str] = []
    if len(rows) != 30:
        issues.append(f"Expected 30 calendar rows; found {len(rows)}.")

    if rows:
        missing_columns = REQUIRED_COLUMNS - set(rows[0].keys())
        if missing_columns:
            issues.append("Missing columns: " + ", ".join(sorted(missing_columns)))

    ids = [r.get("asset_id", "") for r in rows]
    contents = [r.get("utm_content", "") for r in rows]
    links = [r.get("utm_link", "") for r in rows]

    if len(set(ids)) != len(ids):
        issues.append("Asset IDs are not unique.")
    if len(set(contents)) != len(contents):
        issues.append("utm_content values are not unique.")

    for row in rows:
        aid = row.get("asset_id", "")
        params = parse_qs(urlparse(row.get("utm_link", "")).query)

        checks = {
            "utm_source": row.get("utm_source", ""),
            "utm_medium": "social",
            "utm_campaign": "creator_workflow_30day",
            "utm_content": aid.lower(),
        }
        for key, expected in checks.items():
            if params.get(key) != [expected]:
                issues.append(f"{aid}: {key} is missing or does not match {expected!r}.")

        if not row.get("target_metric", "").strip():
            issues.append(f"{aid}: target_metric is blank.")
        if row.get("measurement_window_days") != "7":
            issues.append(f"{aid}: measurement window is not 7 days.")
        if not row.get("tracking_status", "").strip():
            issues.append(f"{aid}: tracking status is blank.")

    print("TRACKING VALIDATION")
    print("Calendar rows:", len(rows))
    print("Unique asset IDs:", len(set(ids)))
    print("Unique UTM content values:", len(set(contents)))
    print("Unique UTM links:", len(set(links)))
    print("Target metrics populated:", sum(bool(r.get("target_metric", "").strip()) for r in rows))
    print("Analytics receipt verified: NO (not tested)")
    print("Rights approved:", sum(str(r.get("rights_checked", "")).lower() == "true" for r in rows), "/ 30")

    if issues:
        print("\nFAILURES:")
        for issue in issues:
            print("-", issue)
        return 1

    print("\nPASS: all 30 rows have unique asset-level UTM tags and target metrics.")
    print("NOTE: this validates tag construction, not live analytics collection or attribution.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
