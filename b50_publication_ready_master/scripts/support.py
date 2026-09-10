from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


VALID_IDENTIFICATION = {
    "IDENTIFIED",
    "PARTIALLY_IDENTIFIED",
    "UNIDENTIFIED",
}

VALID_SUPPORT = {
    "SUPPORTED",
    "PARTIAL_SUPPORT",
    "UNSUPPORTED",
}


def validate_input(frame: pd.DataFrame) -> None:
    required = {
        "variant_id",
        "mechanism_dimension",
        "lower_bound",
        "upper_bound",
        "identification_status",
        "support_status",
        "uncertainty_type",
        "source_dataset",
    }

    missing = sorted(required - set(frame.columns))
    if missing:
        raise ValueError(f"Missing required mechanism columns: {missing}")

    if frame["variant_id"].isna().any():
        raise ValueError("variant_id contains missing values.")

    if frame["mechanism_dimension"].isna().any():
        raise ValueError("mechanism_dimension contains missing values.")

    if frame["lower_bound"].isna().any():
        raise ValueError("lower_bound contains missing values.")

    if frame["upper_bound"].isna().any():
        raise ValueError("upper_bound contains missing values.")

    invalid_identification = (
        set(frame["identification_status"].dropna().unique())
        - VALID_IDENTIFICATION
    )
    if invalid_identification:
        raise ValueError(
            f"Invalid identification_status values: "
            f"{sorted(invalid_identification)}"
        )

    invalid_support = (
        set(frame["support_status"].dropna().unique())
        - VALID_SUPPORT
    )
    if invalid_support:
        raise ValueError(
            f"Invalid support_status values: {sorted(invalid_support)}"
        )

    bad_bounds = frame["lower_bound"] > frame["upper_bound"]
    if bad_bounds.any():
        raise ValueError(
            f"Found {int(bad_bounds.sum())} rows with lower_bound > upper_bound."
        )


def determine_abstention(row: pd.Series) -> tuple[str, str]:
    if row["identification_status"] == "UNIDENTIFIED":
        return "ABSTAIN", "unidentified_mechanism"

    if row["support_status"] == "UNSUPPORTED":
        return "ABSTAIN", "unsupported_mechanism_region"

    if row["support_status"] == "PARTIAL_SUPPORT":
        return "ABSTAIN", "partial_support_requires_explicit_rule"

    if pd.isna(row["lower_bound"]) or pd.isna(row["upper_bound"]):
        return "ABSTAIN", "missing_mechanism_bounds"

    if row["lower_bound"] > row["upper_bound"]:
        return "ABSTAIN", "invalid_mechanism_interval"

    return "ELIGIBLE", "supported_identified_or_partially_identified"


def classify(frame: pd.DataFrame) -> pd.DataFrame:
    validate_input(frame)

    decisions = frame.apply(
        determine_abstention,
        axis=1,
        result_type="expand",
    )

    decisions.columns = ["prediction_status", "abstention_reason"]

    output = frame.copy()
    output[decisions.columns] = decisions

    output["interval_width"] = (
        output["upper_bound"] - output["lower_bound"]
    )

    output["mechanism_midpoint"] = (
        output["lower_bound"] + output["upper_bound"]
    ) / 2.0

    return output


def summary(frame: pd.DataFrame) -> dict:
    classified = classify(frame)

    status_counts = (
        classified["prediction_status"]
        .value_counts()
        .sort_index()
        .to_dict()
    )

    reason_counts = (
        classified["abstention_reason"]
        .value_counts()
        .sort_index()
        .to_dict()
    )

    return {
        "project": "B50 mechanism-aware pharmacological rescueability",
        "interface_version": "B50-MECHANISM-INTERFACE-v1",
        "rows": int(len(classified)),
        "prediction_status_counts": {
            str(k): int(v) for k, v in status_counts.items()
        },
        "abstention_reason_counts": {
            str(k): int(v) for k, v in reason_counts.items()
        },
        "eligible_fraction": float(
            (classified["prediction_status"] == "ELIGIBLE").mean()
        ),
        "abstention_fraction": float(
            (classified["prediction_status"] == "ABSTAIN").mean()
        ),
        "policy": (
            "B50 predicts only inside declared support. "
            "Partial support abstains until a separate sensitivity rule "
            "is explicitly prespecified."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--summary", type=Path, required=True)
    args = parser.parse_args()

    frame = pd.read_csv(args.input)
    classified = classify(frame)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.summary.parent.mkdir(parents=True, exist_ok=True)

    classified.to_csv(args.out, index=False)

    args.summary.write_text(
        json.dumps(summary(frame), indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"Wrote: {args.out}")
    print(f"Wrote: {args.summary}")


if __name__ == "__main__":
    main()
