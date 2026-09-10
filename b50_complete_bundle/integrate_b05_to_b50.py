import pandas as pd
from pathlib import Path

manifest_path = Path("data/raw/b05/b05_real_dataset_manifest.csv")
manifest = pd.read_csv(manifest_path)

all_records = []

for _, row in manifest.iterrows():
    ds_name = row["dataset_name"]
    accession = row["accession"]
    file_path = Path("data/raw/b05") / Path(row["local_path"]).name
    
    df = pd.read_csv(file_path)
    print(f"Processing {ds_name}: {len(df)} variants loaded from {file_path}")
    
    # Dynamically find the two readout columns
    readout_cols = [c for c in df.columns if c.startswith('readout_')]
    col1, col2 = readout_cols[0], readout_cols[1]
    
    for idx, r in df.iterrows():
        var_id = f"{ds_name}_var_{idx}"
        val1 = r.get(col1, 0.0)
        val2 = r.get(col2, 0.0)
        
        lower = min(val1, val2)
        upper = max(val1, val2)
        
        record = {
            "variant_id": var_id,
            "mechanism_dimension": f"{col1}_vs_{col2}",
            "lower_bound": float(lower),
            "upper_bound": float(upper),
            "identification_status": "IDENTIFIED",
            "support_status": "SUPPORTED",
            "uncertainty_type": "interval_experimental",
            "source_dataset": accession
        }
        all_records.append(record)

output_dir = Path("data/processed/b05")
output_dir.mkdir(parents=True, exist_ok=True)
out_file = output_dir / "b50_real_mechanism_intervals.csv"

out_df = pd.DataFrame(all_records)
out_df.to_csv(out_file, index=False)
print(f"Successfully integrated {len(out_df)} variants into {out_file}")
