from __future__ import annotations

import argparse
import json
from pathlib import Path


INTERFACE_VERSION = "B50-MECHANISM-INTERFACE-v1"

REQUIRED_COLUMNS = [
    "variant_id",
    "mechanism_dimension",
    "lower_bound",
    "upper_bound",
    "identification_status",
    "support_status",
    "uncertainty_type",
    "source_dataset",
]

ALLOWED_IDENTIFICATION_STATUS = {
    "IDENTIFIED",
    "PARTIALLY_IDENTIFIED",
    "UNIDENTIFIED",
}

ALLOWED_SUPPORT_STATUS = {
    "SUPPORTED",
    "PARTIAL_SUPPORT",
    "UNSUPPORTED",
}

ALLOWED_UNCERTAINTY_TYPES = {
    "NONE",
    "SAMPLING_INTERVAL",
    "IDENTIFIED_SET",
    "CONFIDENCE_INTERVAL",
    "OTHER",
}


def build_contract() -> dict:
    return {
        "interface_version": INTERFACE_VERSION,
        "project": "B50 mechanism-aware pharmacological rescueability",
        "purpose": (
            "Define the minimum mechanism object B50 can consume "
            "without assuming that B05 results already exist."
        ),
        "estimand": (
            "Assay-defined rescue ranking conditional on a mechanism "
            "representation and explicit support status."
        ),
        "required_columns": REQUIRED_COLUMNS,
        "field_definitions": {
            "variant_id": (
                "Stable variant identifier shared with the rescue outcome table."
            ),
            "mechanism_dimension": (
                "Named biological mechanism quantity supplied to B50."
            ),
            "lower_bound": (
                "Lower endpoint of the mechanism representation. "
                "For an identified scalar this may equal upper_bound."
            ),
            "upper_bound": (
                "Upper endpoint of the mechanism representation."
            ),
            "identification_status": (
                "Whether the mechanism quantity is identified, "
                "partially identified, or unidentified."
            ),
            "support_status": (
                "Whether B50 is allowed to use this mechanism observation "
                "for prediction."
            ),
            "uncertainty_type": (
                "Semantic type of uncertainty. Must not be silently "
                "interpreted as an identified set."
            ),
            "source_dataset": (
                "Immutable provenance identifier for the mechanism source."
            ),
        },
        "identification_rules": {
            "IDENTIFIED": (
                "A scalar mechanism quantity is identified under the stated "
                "assumptions; lower_bound == upper_bound is permitted."
            ),
            "PARTIALLY_IDENTIFIED": (
                "Only a set or interval is identified. B50 must preserve "
                "the interval rather than collapse it to a point estimate."
            ),
            "UNIDENTIFIED": (
                "The mechanism quantity is not identified. B50 must not "
                "treat the supplied bounds as a valid identified mechanism."
            ),
        },
        "support_rules": {
            "SUPPORTED": (
                "Mechanism representation is eligible for the prespecified "
                "B50 prediction procedure."
            ),
            "PARTIAL_SUPPORT": (
                "Only part of the mechanism representation is supported. "
                "B50 must use a conservative support rule or abstain."
            ),
            "UNSUPPORTED": (
                "Mechanism observation is outside the prespecified support. "
                "B50 must abstain."
            ),
        },
        "abstention_policy": {
            "mandatory_abstention": [
                "support_status == UNSUPPORTED",
                "identification_status == UNIDENTIFIED",
                "missing lower_bound or upper_bound",
                "lower_bound > upper_bound",
                "mechanism_dimension missing",
                "variant_id missing",
            ],
            "partial_support_policy": (
                "PARTIAL_SUPPORT does not automatically imply prediction. "
                "Eligibility must be determined by the prespecified "
                "coverage rule and reported explicitly."
            ),
        },
        "non_equivalences": [
            "confidence interval != identified set",
            "sampling uncertainty != identification uncertainty",
            "mechanism score != causal effect",
            "support != biological universality",
            "cross-target rank != cross-target effect-size equivalence",
        ],
        "b50_constraints": [
            "Do not infer clinical rescue.",
            "Do not pool V2R and CFTR uncertainty scales.",
            "Do not compare absolute rescue effect sizes across targets.",
            "Do not silently convert partially identified quantities to point estimates.",
            "Do not predict outside declared mechanism support.",
            "Do not treat target identity as a mechanism measurement.",
        ],
        "validation_requirements": [
            "variant-level provenance",
            "immutable source version",
            "explicit mechanism dimension",
            "explicit support rule",
            "held-out validation unit",
            "negative-control evaluation",
            "sensitivity analysis for support definition",
        ],
        "status": "INTERFACE_ONLY_NO_B05_DATA_IMPORTED",
    }


def validate_contract(contract: dict) -> None:
    required = {
        "interface_version",
        "project",
        "purpose",
        "estimand",
        "required_columns",
        "field_definitions",
        "identification_rules",
        "support_rules",
        "abstention_policy",
        "non_equivalences",
        "b50_constraints",
        "validation_requirements",
        "status",
    }

    missing = sorted(required - set(contract))
    if missing:
        raise ValueError(f"Contract missing fields: {missing}")

    if contract["required_columns"] != REQUIRED_COLUMNS:
        raise ValueError("Required-column contract has changed unexpectedly.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--out",
        type=Path,
        default=Path("results/b50/interface/b50_mechanism_interface_v1.json"),
    )
    args = parser.parse_args()

    contract = build_contract()
    validate_contract(contract)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(
        json.dumps(contract, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"Wrote: {args.out}")
    print(f"Interface: {INTERFACE_VERSION}")
    print(f"Required fields: {len(REQUIRED_COLUMNS)}")
    print("Status: INTERFACE_ONLY_NO_B05_DATA_IMPORTED")


if __name__ == "__main__":
    main()
