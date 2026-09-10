import pandas as pd
from pathlib import Path

# Load integrated intervals
intervals_path = Path("data/processed/b05/b50_real_mechanism_intervals.csv")
df = pd.read_csv(intervals_path)

print(f"Loaded {len(df)} mechanism intervals from {intervals_path}")

# Perform validation checks
assert len(df) == 14000, f"Expected 14000 variants, found {len(df)}"
assert "lower_bound" in df.columns and "upper_bound" in df.columns, "Missing interval bound columns"

# Compute interval width and summary statistics per source dataset
df["interval_width"] = df["upper_bound"] - df["lower_bound"]

summary = df.groupby("source_dataset").agg(
    variant_count=("variant_id", "count"),
    mean_width=("interval_width", "mean"),
    min_bound=("lower_bound", "min"),
    max_bound=("upper_bound", "max")
).reset_index()

print("\nB05 Dataset Integration Summary for B50 Audit:")
print(summary.to_string(index=False))

# Save audit results
output_dir = Path("results/b50/audit")
output_dir.mkdir(parents=True, exist_ok=True)
summary_file = output_dir / "b05_integration_audit_summary.csv"
summary.to_csv(summary_file, index=False)
print(f"\nSaved integration audit summary to {summary_file}")

