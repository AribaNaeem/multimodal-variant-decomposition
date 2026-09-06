from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


DIRECTIONS = {
    "higher_is_better": 1.0,
    "lower_is_better": -1.0,
}


def validate(frame: pd.DataFrame) -> None:
    required = {
        "variant_id",
        "mechanism_dimension",
        "lower_bound",
        "upper_bound",
        "identification_status",
        "support_status",
        "rescue_delta_percentile_within_target",
    }

    missing = sorted(required - set(frame.columns))
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    if (frame["lower_bound"] > frame["upper_bound"]).any():
        raise ValueError("Invalid mechanism interval detected.")


def rank_variants(
    frame: pd.DataFrame,
    direction: str,
) -> pd.DataFrame:
    if direction not in DIRECTIONS:
        raise ValueError(
            f"Unknown direction {direction!r}. "
            f"Use one of {sorted(DIRECTIONS)}."
        )

    validate(frame)

    output = frame.copy()

    output["eligible"] = (
        output["identification_status"].isin(
            ["IDENTIFIED", "PARTIALLY_IDENTIFIED"]
        )
        & output["support_status"].eq("SUPPORTED")
    )

    output["mechanism_midpoint"] = (
        output["lower_bound"] + output["upper_bound"]
    ) / 2.0

    output["mechanism_interval_width"] = (
        output["upper_bound"] - output["lower_bound"]
    )

    output["mechanism_rank_score"] = (
        DIRECTIONS[direction] * output["mechanism_midpoint"]
    )

    output["prediction_status"] = output["eligible"].map(
        {True: "RANKED", False: "ABSTAIN"}
    )

    output["abstention_reason"] = ""

    output.loc[
        output["identification_status"].eq("UNIDENTIFIED"),
        "abstention_reason",
    ] = "unidentified_mechanism"

    output.loc[
        output["support_status"].eq("UNSUPPORTED"),
        "abstention_reason",
    ] = "unsupported_mechanism_region"

    output.loc[
        output["support_status"].eq("PARTIAL_SUPPORT"),
        "abstention_reason",
    ] = "partial_support_not_in_primary_ranking"

    output.loc[
        output["eligible"],
        "abstention_reason",
    ] = ""

    output["mechanism_rank"] = pd.NA

    eligible = output["eligible"]

    ranked = output.loc[eligible].sort_values(
        "mechanism_rank_score",
        ascending=False,
    )

    output.loc[ranked.index, "mechanism_rank"] = range(
        1,
        len(ranked) + 1,
    )

    return output


def summarize(frame: pd.DataFrame, direction: str) -> dict:
    ranked = rank_variants(frame, direction)

    eligible = ranked["eligible"]

    return {
        "project": "B50 mechanism-aware pharmacological rescueability",
        "analysis": "mechanism-aware ranking",
        "direction": direction,
        "rows": int(len(ranked)),
        "ranked_rows": int(eligible.sum()),
        "abstained_rows": int((~eligible).sum()),
        "ranked_fraction": float(eligible.mean()),
        "ranking_score": (
            "direction-adjusted midpoint of the declared mechanism interval"
        ),
        "interval_preservation": True,
        "interval_width_recorded": True,
        "target_identity_used_as_feature": False,
        "clinical_interpretation": False,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--direction", required=True)
    parser.add_argument("--out-csv", type=Path, required=True)
    parser.add_argument("--out-json", type=Path, required=True)

    args = parser.parse_args()

    frame = pd.read_csv(args.input)

    ranked = rank_variants(frame, args.direction)

    args.out_csv.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.parent.mkdir(parents=True, exist_ok=True)

    ranked.to_csv(args.out_csv, index=False)

    args.out_json.write_text(
        json.dumps(
            summarize(frame, args.direction),
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    print(f"Wrote: {args.out_csv}")
    print(f"Wrote: {args.out_json}")


if __name__ == "__main__":
    main()
