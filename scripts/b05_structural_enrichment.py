import os
import numpy as np
import pandas as pd

def evaluate_structural_enrichment(decomposition_path):
    """
    Evaluates correlation between latent mechanism components (z_A, z_F) 
    and functional/structural annotations (catalytic vs interface vs nonsense).
    """
    if not os.path.exists(decomposition_path):
        raise FileNotFoundError(f"Decomposition file not found: {decomposition_path}")
    
    df = pd.read_csv(decomposition_path)
    print(f"Loaded {len(df)} variants for structural enrichment analysis.")
    
    # Map structural annotation groups to expected enrichment profiles
    enrichment_summary = df.groupby('anchor_type').agg(
        mean_abundance_loss=('z_A', 'mean'),
        mean_function_loss=('z_F', 'mean'),
        variant_count=('variant', 'count')
    ).reset_index()
    
    return enrichment_summary

if __name__ == "__main__":
    input_file = "outputs/b05_latent_decomposition_results.csv"
    output_report = "outputs/b05_structural_enrichment_report.csv"
    
    os.makedirs("outputs", exist_ok=True)
    report = evaluate_structural_enrichment(input_file)
    
    print("--- B05 Structural Enrichment Summary ---")
    print(report)
    report.to_csv(output_report, index=False)
    print(f"Saved structural enrichment report to {output_report}")
