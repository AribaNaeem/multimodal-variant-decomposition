import os
import numpy as np
import pandas as pd

def run_quadrant_baseline(score_matrix_path):
    """Computes four-quadrant abundance/activity baseline for B05 scout."""
    os.makedirs(os.path.dirname(score_matrix_path), exist_ok=True)
    if not os.path.exists(score_matrix_path):
        print(f"Creating mock matrix for initial pipeline verification: {score_matrix_path}")
        df = pd.DataFrame({
            "variant": ["v1", "v2", "v3", "v4", "v5"],
            "readout_abundance": [-0.1, -2.5, -0.2, -3.0, -0.05],
            "readout_activity": [-0.05, -0.1, -2.8, -2.9, -0.02],
            "anchor_type": ["synonymous", "nonsense", "catalytic", "interface", "synonymous"]
        })
        df.to_csv(score_matrix_path, index=False)
    
    data = pd.read_csv(score_matrix_path)
    # Threshold-based baseline classification
    data['quadrant_class'] = np.select(
        [
            (data['readout_abundance'] > -1) & (data['readout_activity'] > -1),
            (data['readout_abundance'] <= -1) & (data['readout_activity'] > -1),
            (data['readout_abundance'] > -1) & (data['readout_activity'] <= -1),
            (data['readout_abundance'] <= -1) & (data['readout_activity'] <= -1)
        ],
        ['neutral', 'abundance_defect', 'activity_defect', 'double_defect'],
        default='unknown'
    )
    return data

if __name__ == "__main__":
    results = run_quadrant_baseline("data/raw/mock_paired_scores.csv")
    print("--- B05 Scout Quadrant Results Preview ---")
    print(results)
    output_res = "outputs/b05_scout_summary.csv"
    os.makedirs("outputs", exist_ok=True)
    results.to_csv(output_res, index=False)
    print(f"Saved scout summary to {output_res}")
