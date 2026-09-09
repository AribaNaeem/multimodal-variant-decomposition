from pathlib import Path
import csv
import json
from datetime import date

ROOT = Path(__file__).resolve().parents[2]

INPUT = ROOT / "results/b05/audit/b05_dataset_source_audit.csv"
OUTPUT = ROOT / "results/b05/audit/b05_dataset_source_audit.json"

with INPUT.open(newline="", encoding="utf-8") as handle:
    rows = list(csv.DictReader(handle))

report = {
    "audit_date": str(date.today()),
    "audit_type": "B05 paired-data availability pre-model audit",
    "controlling_status": "PRE_MODEL_AUDIT_ONLY",
    "datasets": rows,
    "rules": {
        "minimum_defensible_paired_proteins": 3,
        "required": [
            "paired assay measurements",
            "variant-level overlap",
            "replication definition",
            "controls or anchors",
            "missingness characterization",
            "assay/platform provenance",
            "whole-protein holdout feasibility",
            "anchor holdout feasibility",
            "independent assay/readout where required"
        ]
    }
}

OUTPUT.write_text(
    json.dumps(report, indent=2) + "\n",
    encoding="utf-8",
)

print(f"Wrote {OUTPUT}")
print(f"Candidate datasets: {len(rows)}")
