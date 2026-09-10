from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import pandas as pd


def endpoint_records(path: Path) -> dict[str, dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    return {row["endpoint_id"]: row for row in rows}


def dataset_summary(table: pd.DataFrame, label: str) -> dict[str, int | str]:
    return {
        "label": label,
        "rows": int(len(table)),
        "missense_rows": int(table["is_missense"].sum()),
        "complete_rescue_measurements": int(
            table["complete_rescue_measurement"].sum()
        ),
    }


def check(name: str, left: str, right: str, status: str, rationale: str) -> dict[str, str]:
    return {
        "attribute": name,
        "v2r": left,
        "cftr_parental": right,
        "status": status,
        "rationale": rationale,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--endpoints", type=Path, required=True)
    parser.add_argument("--v2r", type=Path, required=True)
    parser.add_argument("--cftr", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()

    endpoints = endpoint_records(args.endpoints)
    v2r_endpoint = endpoints["v2r_tolvaptan_surface_expression"]
    cftr_endpoint = endpoints["cftr_vx445_vx661_parental_surface_expression"]

    v2r = pd.read_csv(args.v2r)
    cftr = pd.read_csv(args.cftr)
    cftr_parental = cftr.loc[cftr["context"].eq("parental")].copy()

    checks = [
        check(
            "endpoint_domain",
            v2r_endpoint["endpoint_domain"],
            cftr_endpoint["endpoint_domain"],
            "PASS",
            "Both source tables quantify a plasma-membrane/surface-expression outcome.",
        ),
        check(
            "intervention",
            v2r_endpoint["intervention"],
            cftr_endpoint["intervention"],
            "REVIEW_REQUIRED",
            "Different drugs, protein targets, and pharmacological mechanisms.",
        ),
        check(
            "intervention_class",
            v2r_endpoint["intervention_class"],
            cftr_endpoint["intervention_class"],
            "REVIEW_REQUIRED",
            "Both are rescue-oriented small-molecule interventions, but target-specific action is unresolved.",
        ),
        check(
            "measurement_scale",
            v2r_endpoint["scale"],
            cftr_endpoint["scale"],
            "BLOCK",
            "V2R uses a normalized surface-expression score; CFTR uses relative intensity normalized to wild type.",
        ),
        check(
            "uncertainty_interface",
            "reported SEM",
            "reported standard deviation",
            "BLOCK",
            "Uncertainty types differ and cannot be treated as interchangeable.",
        ),
        check(
            "experimental_context",
            v2r_endpoint["cell_system"],
            cftr_endpoint["cell_system"],
            "REVIEW_REQUIRED",
            "V2R cell system and timing still require source-methods verification.",
        ),
        check(
            "mechanism_intervals_from_B05",
            "not integrated",
            "not integrated",
            "BLOCK",
            "B05 mechanism intervals are required before mechanism-aware modeling.",
        ),
    ]

    blockers = [row["attribute"] for row in checks if row["status"] == "BLOCK"]
    report = {
        "project": "B50 mechanism-aware pharmacological rescueability",
        "primary_comparison": "AVPR2/tolvaptan versus CFTR/VX-445+VX-661 parental",
        "dataset_summaries": [
            dataset_summary(v2r, "V2R all variants"),
            dataset_summary(cftr_parental, "CFTR parental context"),
        ],
        "checks": checks,
        "cross_target_modeling_allowed": False,
        "blocking_conditions": blockers,
        "next_action": (
            "Obtain B05 mechanism intervals; define a prespecified scale-harmonization "
            "rule; and verify V2R assay context before any transfer model."
        ),
    }

    args.out_dir.mkdir(parents=True, exist_ok=True)
    json_path = args.out_dir / "b50_compatibility_audit.json"
    csv_path = args.out_dir / "b50_compatibility_checks.csv"

    json_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(checks[0]))
        writer.writeheader()
        writer.writerows(checks)

    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
