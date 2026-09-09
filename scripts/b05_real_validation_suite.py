import os
import numpy as np
import pandas as pd

def run_real_validation():
    input_path = "outputs/b05_real_latent_decomposition_master.csv"
    if not os.path.exists(input_path):
        raise FileNotFoundError("Master real decomposition file not found.")
    
    df = pd.read_csv(input_path)
    print(f"Loaded master real decomposition with {len(df)} records across datasets.")
    
    # 1. Protein Holdout Evaluation across real dataset groups
    evaluation_log = []
    unique_sources = df['source_dataset'].unique()
    
    print(f"\nExecuting real leave-one-dataset-out cross-validation across: {list(unique_sources)}")
    for held_out in unique_sources:
        train_set = df[df['source_dataset'] != held_out]
        test_set = df[df['source_dataset'] == held_out]
        
        pred_za = train_set['z_A'].mean()
        pred_zf = train_set['z_F'].mean()
        
        mae_a = np.mean(np.abs(test_set['z_A'] - pred_za))
        mae_f = np.mean(np.abs(test_set['z_F'] - pred_zf))
        
        evaluation_log.append({
            "held_out_dataset": held_out,
            "test_samples": len(test_set),
            "mae_z_A": mae_a,
            "mae_z_F": mae_f
        })
        
    eval_df = pd.DataFrame(evaluation_log)
    os.makedirs("outputs", exist_ok=True)
    eval_df.to_csv("outputs/b05_real_protein_holdout_report.csv", index=False)
    print("--- Real Protein Holdout Report ---")
    print(eval_df)
    
    # 2. Structural Enrichment Summary
    enrichment = df.groupby('anchor_type').agg(
        mean_z_A=('z_A', 'mean'),
        mean_z_F=('z_F', 'mean'),
        count=('variant', 'count')
    ).reset_index()
    enrichment.to_csv("outputs/b05_real_structural_enrichment_report.csv", index=False)
    print("\n--- Real Structural Enrichment Summary ---")
    print(enrichment)

if __name__ == "__main__":
    run_real_validation()
