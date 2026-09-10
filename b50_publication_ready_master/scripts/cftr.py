from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd


SHEETS = {
    "All_variants": "parental",
    "All_variants CANX KO": "canx_ko",
}

# Column locations are fixed by the published master workbook layout.
COLUMN_INDEX = {
    "subdomain": 0,
    "nucleotide_variant": 1,
    "variant_id": 2,
    "baseline_scaled_intensity": 3,
    "baseline_scaled_intensity_sd": 4,
    "baseline_score": 5,
    "baseline_score_sd": 6,
    "combo_scaled_intensity": 15,
    "combo_scaled_intensity_sd": 16,
    "combo_score": 17,
    "combo_score_sd": 18,
    "variant_class": 20,
}


def sha256sum(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def col(frame: pd.DataFrame, index: int, name: str) -> pd.Series:
    if frame.shape[1] <= index:
        raise ValueError(
            f"Sheet has {frame.shape[1]} columns; cannot read {name} at index {index}."
        )
    return frame.iloc[:, index]


def extract_context(workbook: Path, sheet: str, context: str) -> pd.DataFrame:
    raw = pd.read_excel(workbook, sheet_name=sheet, header=0)

    output = pd.DataFrame(
        {
            "dataset_id": "cftr_canx_vx445_surface_expression_2025",
            "target": "CFTR",
            "context": context,
            "subdomain": col(raw, COLUMN_INDEX["subdomain"], "subdomain").ffill(),
            "nucleotide_variant": col(
                raw, COLUMN_INDEX["nucleotide_variant"], "nucleotide_variant"
            ),
            "variant_id": col(raw, COLUMN_INDEX["variant_id"], "variant_id"),
            "baseline_scaled_intensity": pd.to_numeric(
                col(raw, COLUMN_INDEX["baseline_scaled_intensity"], "baseline intensity"),
                errors="coerce",
            ),
            "baseline_scaled_intensity_sd": pd.to_numeric(
                col(raw, COLUMN_INDEX["baseline_scaled_intensity_sd"], "baseline SD"),
                errors="coerce",
            ),
            "baseline_score": pd.to_numeric(
                col(raw, COLUMN_INDEX["baseline_score"], "baseline score"),
                errors="coerce",
            ),
            "baseline_score_sd": pd.to_numeric(
                col(raw, COLUMN_INDEX["baseline_score_sd"], "baseline score SD"),
                errors="coerce",
            ),
            "corrector": "VX-445+VX-661",
            "corrector_scaled_intensity": pd.to_numeric(
                col(raw, COLUMN_INDEX["combo_scaled_intensity"], "combo intensity"),
                errors="coerce",
            ),
            "corrector_scaled_intensity_sd": pd.to_numeric(
                col(raw, COLUMN_INDEX["combo_scaled_intensity_sd"], "combo intensity SD"),
                errors="coerce",
            ),
            "corrector_score": pd.to_numeric(
                col(raw, COLUMN_INDEX["combo_score"], "combo score"),
                errors="coerce",
            ),
            "corrector_score_sd": pd.to_numeric(
                col(raw, COLUMN_INDEX["combo_score_sd"], "combo score SD"),
                errors="coerce",
            ),
            "reported_variant_class_raw": col(
                raw, COLUMN_INDEX["variant_class"], "reported variant class"
            ),
        }
    )

    output = output[output["variant_id"].notna()].copy()
    output["variant_id"] = output["variant_id"].astype(str).str.strip()
    output["reported_variant_class_raw"] = (
        output["reported_variant_class_raw"].astype(str).str.strip()
    )

    # The workbook labels only a small subset of variant classes explicitly.
    # A missense call is therefore made only for standard one-residue substitutions.
    output["is_missense"] = output["variant_id"].str.fullmatch(
        r"[ACDEFGHIKLMNPQRSTVWY]\d+[ACDEFGHIKLMNPQRSTVWY]",
        na=False,
    )
    output["variant_class"] = output["is_missense"].map({
        True: "missense_by_protein_substitution_pattern",
        False: "other_or_unresolved",
    })

    output["rescue_delta"] = (
        output["corrector_score"] - output["baseline_score"]
    )
    output["rescue_delta_sd_naive"] = (
        output["corrector_score_sd"] ** 2 + output["baseline_score_sd"] ** 2
    ) ** 0.5
    output["uncertainty_type"] = (
        "naive_independence_combination_of_reported_standard_deviations"
    )

    output["complete_rescue_measurement"] = (
        output["is_missense"]
        & output["baseline_score"].notna()
        & output["corrector_score"].notna()
        & output["baseline_score_sd"].notna()
        & output["corrector_score_sd"].notna()
    )

    duplicates = output.duplicated(["context", "variant_id"], keep=False)
    if duplicates.any():
        duplicated_ids = output.loc[duplicates, "variant_id"].tolist()
        raise ValueError(f"Duplicate CFTR variants found: {duplicated_ids[:10]}")

    return output


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out-csv", type=Path, required=True)
    parser.add_argument("--summary", type=Path, required=True)
    args = parser.parse_args()

    tables = [
        extract_context(args.input, sheet, context)
        for sheet, context in SHEETS.items()
    ]
    output = pd.concat(tables, ignore_index=True).sort_values(
        ["context", "variant_id"]
    )

    summary = {
        "dataset_id": "cftr_canx_vx445_surface_expression_2025",
        "source_file": str(args.input),
        "source_sha256": sha256sum(args.input),
        "total_rows": int(len(output)),
        "contexts": {
            context: {
                "rows": int((output["context"] == context).sum()),
                "missense_rows": int(
                    ((output["context"] == context) & output["is_missense"]).sum()
                ),
                "complete_rescue_measurements": int(
                    (
                        (output["context"] == context)
                        & output["complete_rescue_measurement"]
                    ).sum()
                ),
            }
            for context in sorted(output["context"].unique())
        },
        "outcome_definition": (
            "VX-445+VX-661 relative-intensity score minus DMSO relative-intensity score"
        ),
        "uncertainty_definition": (
            "sqrt(corrector_score_sd^2 + baseline_score_sd^2); "
            "independence approximation using published standard deviations"
        ),
        "warning": (
            "CFTR parental and CANX-knockout contexts are retained separately. "
            "This table is not yet cross-target harmonized with V2R."
        ),
    }

    args.out_csv.parent.mkdir(parents=True, exist_ok=True)
    args.summary.parent.mkdir(parents=True, exist_ok=True)
    output.to_csv(args.out_csv, index=False)
    args.summary.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
