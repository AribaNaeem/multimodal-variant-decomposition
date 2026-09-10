from __future__ import annotations

import argparse
import csv
import itertools
import json
from pathlib import Path
from typing import Any

SOURCE_REQUIRED = (
    "dataset_id",
    "target",
    "publication",
    "data_url",
    "data_version",
    "raw_data_public",
    "variant_level_rescue",
    "mechanism_map_available",
    "biological_replicates",
    "reference_status",
)

ENDPOINT_REQUIRED = (
    "endpoint_id",
    "source_dataset_id",
    "target",
    "intervention",
    "intervention_class",
    "endpoint_domain",
    "readout_type",
    "scale",
    "comparator",
    "timepoint_h",
    "cell_system",
    "variant_universe",
    "raw_data_public",
    "biological_replicates",
    "status",
)

COMPARABILITY_FIELDS = (
    "intervention_class",
    "endpoint_domain",
    "readout_type",
    "scale",
    "comparator",
)


def clean(value: Any) -> str:
    return "" if value is None else str(value).strip()


def is_true(value: Any) -> bool:
    return clean(value).lower() in {"1", "true", "yes", "y"}


def as_int(value: Any) -> int:
    try:
        return int(clean(value))
    except ValueError:
        return 0


def assess_source(source: dict[str, Any]) -> dict[str, Any]:
    missing = [field for field in SOURCE_REQUIRED if clean(source.get(field)) == ""]
    gates = {
        "reference_verified": clean(source.get("reference_status")).upper() == "VERIFIED",
        "raw_data_public": is_true(source.get("raw_data_public")),
        "variant_level_rescue_available": is_true(source.get("variant_level_rescue")),
        "mechanism_map_available": is_true(source.get("mechanism_map_available")),
        "biological_replicates_recorded": as_int(source.get("biological_replicates")) > 0,
    }
    return {
        "dataset_id": clean(source.get("dataset_id")),
        "target": clean(source.get("target")),
        "eligible_for_modeling": not missing and all(gates.values()),
        "missing_fields": missing,
        "failed_gates": [name for name, passed in gates.items() if not passed],
        "notes": clean(source.get("notes")),
    }


def endpoint_missing_fields(row: dict[str, str]) -> list[str]:
    return [field for field in ENDPOINT_REQUIRED if clean(row.get(field)) == ""]


def endpoint_is_eligible(row: dict[str, str]) -> bool:
    return (
        not endpoint_missing_fields(row)
        and clean(row["status"]).upper() == "ELIGIBLE"
        and is_true(row["raw_data_public"])
        and as_int(row["biological_replicates"]) > 0
    )


def compare_endpoints(left: dict[str, str], right: dict[str, str]) -> dict[str, str]:
    reasons: list[str] = []

    for field in COMPARABILITY_FIELDS:
        if clean(left[field]).lower() != clean(right[field]).lower():
            reasons.append(f"{field}_mismatch")

    if not endpoint_is_eligible(left):
        reasons.append(f"{left['endpoint_id']}_not_eligible")
    if not endpoint_is_eligible(right):
        reasons.append(f"{right['endpoint_id']}_not_eligible")

    compatible = not reasons
    return {
        "left_endpoint_id": left["endpoint_id"],
        "right_endpoint_id": right["endpoint_id"],
        "left_target": left["target"],
        "right_target": right["target"],
        "compatible_for_cross_target_modeling": str(compatible).lower(),
        "decision": "PASS" if compatible else "REVIEW_OR_EXCLUDE",
        "reasons": ";".join(reasons) if reasons else "all_required_fields_matched",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-registry", type=Path, required=True)
    parser.add_argument("--endpoint-table", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()

    sources = json.loads(args.source_registry.read_text(encoding="utf-8"))
    with args.endpoint_table.open(newline="", encoding="utf-8") as handle:
        endpoints = list(csv.DictReader(handle))

    source_audit = [assess_source(source) for source in sources]
    endpoint_issues = {
        row["endpoint_id"]: endpoint_missing_fields(row)
        for row in endpoints
        if endpoint_missing_fields(row)
    }

    pairs = [
        compare_endpoints(left, right)
        for left, right in itertools.combinations(endpoints, 2)
        if clean(left["target"]).upper() != clean(right["target"]).upper()
    ]

    eligible_sources = sum(row["eligible_for_modeling"] for row in source_audit)
    compatible_pairs = sum(
        row["compatible_for_cross_target_modeling"] == "true" for row in pairs
    )
    models_allowed = eligible_sources >= 2 and compatible_pairs >= 1

    report = {
        "project": "B50 mechanism-aware pharmacological rescueability",
        "eligible_source_count": eligible_sources,
        "compatible_cross_target_pair_count": compatible_pairs,
        "models_allowed": models_allowed,
        "source_audit": source_audit,
        "endpoint_missing_fields": endpoint_issues,
        "next_action": (
            "Proceed to frozen-dataset construction."
            if models_allowed
            else "Do not model. Resolve data-access, metadata, or endpoint-compatibility failures."
        ),
    }

    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "b50_data_audit.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )

    columns = (
        list(pairs[0])
        if pairs
        else [
            "left_endpoint_id",
            "right_endpoint_id",
            "left_target",
            "right_target",
            "compatible_for_cross_target_modeling",
            "decision",
            "reasons",
        ]
    )
    with (args.out_dir / "b50_endpoint_compatibility.csv").open(
        "w", newline="", encoding="utf-8"
    ) as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(pairs)

    print(json.dumps({
        "models_allowed": models_allowed,
        "eligible_source_count": eligible_sources,
        "compatible_cross_target_pair_count": compatible_pairs,
        "next_action": report["next_action"],
    }, indent=2))


if __name__ == "__main__":
    main()
