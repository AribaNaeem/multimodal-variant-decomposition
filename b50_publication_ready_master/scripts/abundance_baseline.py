from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


def rank_percentile(series: pd.Series) -> pd.Series:
    return series.rank(method="average", pct=True)


def build_baseline(frame: pd.DataFrame) -> pd.DataFrame:
    required = {
        "variant_id",
        "target",
        "baseline_score",
        "rescue_delta_percentile_within_target",
    }

    missing = sorted(required - set(frame.columns))
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    output = frame.copy()

    output["abundance_percentile_within_target"] = (
        output.groupby("target")["baseline_score"]
        .transform(rank_percentile)
    )

    output["rescue_percentile"] = (
        output["rescue_delta_percentile_within_target"]
    )

    output["baseline_rank_error"] = (
        output["abundance_percentile_within_target"]
        - output["rescue_percentile"]
    )

    return output


def summarize(frame: pd.DataFrame) -> dict:
    output = build_baseline(frame)

    rows = []

    for target, group in output.groupby("target"):
        spearman = group[
            [
                "abundance_percentile_within_target",
                "rescue_percentile",
            ]
        ].corr(method="spearman").iloc[0, 1]

        pearson = group[
            [
                "abundance_percentile_within_target",
                "rescue_percentile",
            ]
        ].corr(method="pearson").iloc[0, 1]

        rows.append(
            {
                "target": target,
                "n": int(len(group)),
                "spearman_rank_correlation": float(spearman),
                "pearson_correlation": float(pearson),
                "mean_absolute_rank_error": float(
                    group["baseline_rank_error"].abs().mean()
                ),
            }
        )

    return {
        "project": "B50 mechanism-aware pharmacological rescueability",
        "analysis": "abundance-only baseline",
        "predictor": "baseline_score",
        "predictor_harmonization": "within-target percentile rank",
        "outcome": "rescue_delta_percentile_within_target",
        "target_identity_used_as_feature": False,
        "results": rows,
        "interpretation": (
            "This is a descriptive abundance-only comparator. "
            "It does not establish causality or clinical response."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out-csv", type=Path, required=True)
    parser.add_argument("--out-json", type=Path, required=True)

    args = parser.parse_args()

    frame = pd.read_csv(args.input)

    output = build_baseline(frame)
    result = summarize(frame)

    args.out_csv.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.parent.mkdir(parents=True, exist_ok=True)

    output.to_csv(args.out_csv, index=False)

    args.out_json.write_text(
        json.dumps(result, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"Wrote: {args.out_csv}")
    print(f"Wrote: {args.out_json}")


if __name__ == "__main__":
    main()
