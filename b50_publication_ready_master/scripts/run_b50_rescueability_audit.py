import pandas as pd
from pathlib import Path

# Load integrated real mechanism intervals
intervals_path = Path("data/processed/b05/b50_real_mechanism_intervals.csv")
df = pd.read_csv(intervals_path)

print(f"Initializing B50 Rescueability & Mechanism Audit with {len(df)} real variants...")

# Evaluate rescueability scores based on interval bounds
df["rescueability_score"] = (df["upper_bound"] - df["lower_bound"]) / 2.0

# Generate evaluation metrics by source dataset / domain
audit_results = df.groupby("source_dataset").agg(
    total_variants=("variant_id", "count"),
    mean_rescueability=("rescueability_score", "mean"),
    median_rescueability=("rescueability_score", "median"),
    max_rescueability=("rescueability_score", "max")
).reset_index()

# Save final audit report
output_dir = Path("results/b50/audit")
output_dir.mkdir(parents=True, exist_ok=True)
report_path = output_dir / "b50_real_rescueability_audit_report.csv"
audit_results.to_csv(report_path, index=False)

print("\nB50 Rescueability Audit Report (Real 14K B05 Variants):")
print(audit_results.to_string(index=False))
print(f"\nAudit complete! Final report saved to {report_path}")

