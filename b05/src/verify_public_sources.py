#!/usr/bin/env python3

import csv
import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

INPUT = ROOT / "results/b05/audit/b05_dataset_source_audit.csv"
OUTPUT_JSON = ROOT / "results/b05/audit/sources/b05_public_source_verification.json"

required_fields = [
    "dataset_id",
    "protein",
    "assay_1",
    "assay_2",
    "assay_3",
    "paired_variant_overlap",
    "replication_unit",
    "controls",
    "missingness",
    "platform",
    "raw_public",
    "processed_public",
    "whole_protein_holdout",
    "anchor_holdout",
    "independent_readout",
    "source_version",
    "status",
    "notes",
]

with INPUT.open(newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

verification = []

for row in rows:
    record = {
        "dataset_id": row.get("dataset_id", ""),
        "protein": row.get("protein", ""),
        "candidate_assays": [
            x for x in [
                row.get("assay_1", ""),
                row.get("assay_2", ""),
                row.get("assay_3", ""),
            ] if x
        ],
        "source_verified": False,
        "source_version": None,
        "public_raw_data": False,
        "public_processed_data": False,
        "paired_variant_overlap_verified": False,
        "replication_definition_verified": False,
        "controls_or_anchors_verified": False,
        "missingness_verified": False,
        "platform_provenance_verified": False,
        "whole_protein_holdout_feasible": False,
        "anchor_holdout_feasible": False,
        "independent_assay_or_readout_verified": False,
        "source_url": None,
        "source_type": None,
        "verification_status": "NOT_YET_VERIFIED",
        "notes": [],
    }
    verification.append(record)

payload = {
    "audit_date": str(date.today()),
    "audit_type": "B05 real public-source verification",
    "controlling_status": "PRE_MODEL_AUDIT_ONLY",
    "minimum_defensible_paired_proteins": 3,
    "required_checks": required_fields[5:-2],
    "datasets": verification,
}

OUTPUT_JSON.parent.mkdir(parents=True, exist_ok=True)

with OUTPUT_JSON.open("w", encoding="utf-8") as f:
    json.dump(payload, f, indent=2)

print(f"Wrote {OUTPUT_JSON}")
print(f"Candidates queued for verification: {len(verification)}")
