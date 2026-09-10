from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


def within_group_percentile(frame: pd.DataFrame) -> pd.Series:
    return frame["rescue_delta"].rank(method="average", pct=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--v2r", type=Path, required=True)
    parser.add_argument("--cftr", type=Path, required=True)
    parser.add_argument("--out-csv", type=Path, required=True)
    parser.add_argument("--spec-json", type=Path, required=True)
    args = parser.parse_args()

    v2r = pd.read_csv(args.v2r)
    cftr = pd.read_csv(args.cftr)

    v2r = v2r.loc[v2r["complete_rescue_measurement"]].copy()
    v2r_out = pd.DataFrame({
        "source_dataset": "v2r_tolvaptan_surface_expression_2025",
        "target": "AVPR2",
        "context": "parental",
        "intervention": "tolvaptan",
        "variant_id": v2r["variant_id"],
        "baseline_score": v2r["baseline_score"],
        "treated_score": v2r["tolvaptan_score"],
        "rescue_delta": v2r["rescue_delta"],
        "rescue_delta_uncertainty": v2r["rescue_delta_sem_naive"],
        "uncertainty_type": "SEM_derived_independence_approximation",
    })

    cftr = cftr.loc[
        cftr["context"].eq("parental")
        & cftr["complete_rescue_measurement"]
    ].copy()

    cftr_out = pd.DataFrame({
        "source_dataset": "cftr_canx_vx445_surface_expression_2025",
        "target": "CFTR",
        "context": "parental",
        "intervention": "VX-445+VX-661",
        "variant_id": cftr["variant_id"],
        "baseline_score": cftr["baseline_score"],
        "treated_score": cftr["corrector_score"],
        "rescue_delta": cftr["rescue_delta"],
        "rescue_delta_uncertainty": cftr["rescue_delta_sd_naive"],
        "uncertainty_type": "SD_derived_independence_approximation",
    })

    output = pd.concat([v2r_out, cftr_out], ignore_index=True)
    output["rescue_delta_percentile_within_target"] = (
        output.groupby(
            ["source_dataset", "target", "context"]
        )["rescue_delta"]
        .transform(lambda s: s.rank(method="average", pct=True))
    )
    output["ranking_direction"] = "higher_percentile_means_larger_assay_defined_rescue_delta"

    spec = {
        "project": "B50 mechanism-aware pharmacological rescueability",
        "status": "PRE_MODEL_FIXED",
        "estimand": (
            "Within-target percentile rank of continuous assay-defined rescue delta"
        ),
        "rule": (
            "For each target/context separately, rank rescue_delta with average ranks "
            "and divide by the number of complete measurements."
        ),
        "allowed_use": "Cross-target ranking evaluation only.",
        "prohibited_use": [
            "absolute-effect-size comparison between V2R and CFTR",
            "clinical-response interpretation",
            "cross-target uncertainty pooling",
            "model fitting before B05 mechanism intervals are integrated",
        ],
        "remaining_blockers": [
            "uncertainty_interface",
            "B05_mechanism_intervals",
            "intervention_specific_biology",
        ],
        "row_counts": {
            "AVPR2": int((output["target"] == "AVPR2").sum()),
            "CFTR_parental": int((output["target"] == "CFTR").sum()),
        },
    }

    args.out_csv.parent.mkdir(parents=True, exist_ok=True)
    args.spec_json.parent.mkdir(parents=True, exist_ok=True)

    output.to_csv(args.out_csv, index=False)
    args.spec_json.write_text(json.dumps(spec, indent=2), encoding="utf-8")

    print(json.dumps(spec, indent=2))


if __name__ == "__main__":
    main()
