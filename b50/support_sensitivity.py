from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


POLICIES = {
    "strict": {
        "identification": {"IDENTIFIED"},
        "support": {"SUPPORTED"},
    },
    "interval": {
        "identification": {"IDENTIFIED", "PARTIALLY_IDENTIFIED"},
        "support": {"SUPPORTED"},
    },
    "inclusive": {
        "identification": {"IDENTIFIED", "PARTIALLY_IDENTIFIED"},
        "support": {"SUPPORTED", "PARTIAL_SUPPORT"},
    },
}


def classify(frame: pd.DataFrame, policy_name: str) -> pd.DataFrame:
    if policy_name not in POLICIES:
        raise ValueError(f"Unknown policy: {policy_name}")

    policy = POLICIES[policy_name]
    output = frame.copy()

    output["eligible"] = (
        output["identification_status"].isin(policy["identification"])
        & output["support_status"].isin(policy["support"])
        & output["lower_bound"].notna()
        & output["upper_bound"].notna()
        & (output["lower_bound"] <= output["upper_bound"])
    )

    output["support_policy"] = policy_name

    return output


def summarize(frame: pd.DataFrame, policy_name: str) -> dict:
    x = classify(frame, policy_name)

    eligible = int(x["eligible"].sum())
    total = int(len(x))

    by_identification = (
        x.groupby("identification_status")["eligible"]
        .agg(["count", "sum"])
        .reset_index()
    )

    by_support = (
        x.groupby("support_status")["eligible"]
        .agg(["count", "sum"])
        .reset_index()
    )

    return {
        "policy": policy_name,
        "total_rows": total,
        "eligible_rows": eligible,
        "abstained_rows": total - eligible,
        "eligible_fraction": eligible / total if total else 0.0,
        "identification_breakdown": {
            str(row["identification_status"]): {
                "rows": int(row["count"]),
                "eligible": int(row["sum"]),
            }
            for _, row in by_identification.iterrows()
        },
        "support_breakdown": {
            str(row["support_status"]): {
                "rows": int(row["count"]),
                "eligible": int(row["sum"]),
            }
            for _, row in by_support.iterrows()
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out-csv", type=Path, required=True)
    parser.add_argument("--out-json", type=Path, required=True)
    args = parser.parse_args()

    frame = pd.read_csv(args.input)

    all_rows = []
    summaries = []

    for policy_name in POLICIES:
        classified = classify(frame, policy_name)
        all_rows.append(classified)
        summaries.append(summarize(frame, policy_name))

    combined = pd.concat(all_rows, ignore_index=True)

    args.out_csv.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.parent.mkdir(parents=True, exist_ok=True)

    combined.to_csv(args.out_csv, index=False)

    payload = {
        "project": "B50 mechanism-aware pharmacological rescueability",
        "analysis": "support-definition sensitivity",
        "policies": summaries,
        "interpretation": (
            "Sensitivity analysis changes eligibility only. "
            "It does not alter the rescue endpoint or imply that "
            "partial support is equivalent to full support."
        ),
    }

    args.out_json.write_text(
        json.dumps(payload, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"Wrote: {args.out_csv}")
    print(f"Wrote: {args.out_json}")


if __name__ == "__main__":
    main()
