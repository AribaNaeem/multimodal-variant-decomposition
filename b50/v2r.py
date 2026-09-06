from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = {
    "Unnamed: 0",
    "stop",
    "pos",
    "WT_aa",
    "mut_aa",
    "ctrls_comb",
    "ctrls_sem",
    "ctrls_min_cells",
    "Tol_comb",
    "Tol_sem",
    "Tol_min_cells",
}


def sha256sum(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_v2r_table(input_path: Path) -> tuple[pd.DataFrame, dict]:
    raw = pd.read_excel(input_path)

    missing = sorted(REQUIRED_COLUMNS.difference(raw.columns))
    if missing:
        raise ValueError(f"V2R workbook missing required columns: {missing}")

    output = raw.rename(
        columns={
            "Unnamed: 0": "variant_id",
            "pos": "position",
            "WT_aa": "wt_aa",
            "mut_aa": "mut_aa",
            "ctrls_comb": "baseline_score",
            "ctrls_sem": "baseline_sem",
            "ctrls_min_cells": "baseline_min_cells",
            "Tol_comb": "tolvaptan_score",
            "Tol_sem": "tolvaptan_sem",
            "Tol_min_cells": "tolvaptan_min_cells",
        }
    ).copy()

    output["is_stop"] = output["stop"].fillna(True).astype(bool)
    output["is_missense"] = (
        ~output["is_stop"]
        & output["wt_aa"].notna()
        & output["mut_aa"].notna()
        & (output["wt_aa"] != output["mut_aa"])
    )

    output["rescue_delta"] = (
        output["tolvaptan_score"] - output["baseline_score"]
    )
    output["rescue_delta_sem_naive"] = (
        output["tolvaptan_sem"] ** 2 + output["baseline_sem"] ** 2
    ) ** 0.5

    output["has_nonzero_cell_support"] = (
        output["baseline_min_cells"].fillna(0).gt(0)
        & output["tolvaptan_min_cells"].fillna(0).gt(0)
    )
    output["complete_rescue_measurement"] = (
        output["is_missense"]
        & output["has_nonzero_cell_support"]
        & output["baseline_score"].notna()
        & output["tolvaptan_score"].notna()
    )

    feature_columns = [
        "topo",
        "Transmembrane",
        "dist_to_AVP_7KH0",
        "dist_to_Gs_7KH0",
        "delta_hydro",
        "lipid_accessible",
        "ESM1b",
        "alpha_missense",
        "EVE",
        "RaSP",
        "ThermoMPNN",
        "GPCRdb",
    ]
    selected = [
        "variant_id",
        "position",
        "wt_aa",
        "mut_aa",
        "is_stop",
        "is_missense",
        "baseline_score",
        "baseline_sem",
        "baseline_min_cells",
        "tolvaptan_score",
        "tolvaptan_sem",
        "tolvaptan_min_cells",
        "rescue_delta",
        "rescue_delta_sem_naive",
        "has_nonzero_cell_support",
        "complete_rescue_measurement",
    ]
    selected.extend(column for column in feature_columns if column in output.columns)

    output = output[selected].sort_values(["position", "mut_aa"]).reset_index(drop=True)

    summary = {
        "dataset_id": "v2r_tolvaptan_surface_expression_2025",
        "source_file": str(input_path),
        "source_sha256": sha256sum(input_path),
        "total_rows": int(len(output)),
        "missense_rows": int(output["is_missense"].sum()),
        "complete_rescue_measurements": int(output["complete_rescue_measurement"].sum()),
        "stop_rows": int(output["is_stop"].sum()),
        "outcome_definition": "Tol_comb minus ctrls_comb",
        "uncertainty_definition": "sqrt(Tol_sem^2 + ctrls_sem^2); independence approximation",
        "warning": (
            "This is a continuous assay-defined rescue score. "
            "No clinical-rescue interpretation or threshold is applied."
        ),
    }
    return output, summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out-csv", type=Path, required=True)
    parser.add_argument("--summary", type=Path, required=True)
    args = parser.parse_args()

    table, summary = build_v2r_table(args.input)

    args.out_csv.parent.mkdir(parents=True, exist_ok=True)
    args.summary.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(args.out_csv, index=False)
    args.summary.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
