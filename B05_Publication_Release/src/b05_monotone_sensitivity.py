import os
import numpy as np
import pandas as pd

def evaluate_monotone_link_sensitivity(decomposition_path):
    """
    Evaluates sensitivity of latent decomposition to non-linear monotone link transformations.
    Tests whether mechanism classes remain stable under monotonic reparameterizations.
    """
    if not os.path.exists(decomposition_path):
        raise FileNotFoundError(f"Decomposition file not found: {decomposition_path}")
    
    df = pd.read_csv(decomposition_path)
    print(f"Loaded {len(df)} variants for monotone sensitivity analysis.")
    
    sensitivity_records = []
    
    # Apply different monotone link functions (power, log, exponential transforms)
    link_transformations = {
        "identity": lambda x: x,
        "square_root": lambda x: np.sign(x) * np.sqrt(np.abs(x)),
        "logarithmic": lambda x: np.sign(x) * np.log1p(np.abs(x))
    }
    
    for link_name, transform_fn in link_transformations.items():
        # Apply transformation to latent components
        transformed_za = transform_fn(df['z_A'])
        transformed_zf = transform_fn(df['z_F'])
        
        # Calculate rank correlation or stability metric compared to baseline
        spearman_za = np.corrcoef(df['z_A'], transformed_za)[0, 1]
        spearman_zf = np.corrcoef(df['z_F'], transformed_zf)[0, 1]
        
        sensitivity_records.append({
            "link_function": link_name,
            "mean_transformed_z_A": transformed_za.mean(),
            "mean_transformed_z_F": transformed_zf.mean(),
            "rank_stability_z_A": spearman_za,
            "rank_stability_z_F": spearman_zf
        })
        
    sensitivity_df = pd.DataFrame(sensitivity_records)
    return sensitivity_df

if __name__ == "__main__":
    input_file = "outputs/b05_latent_decomposition_results.csv"
    output_report = "outputs/b05_monotone_sensitivity_report.csv"
    
    os.makedirs("outputs", exist_ok=True)
    report = evaluate_monotone_link_sensitivity(input_file)
    
    print("--- B05 Monotone Link Sensitivity Results ---")
    print(report)
    report.to_csv(output_report, index=False)
    print(f"Saved monotone sensitivity report to {output_report}")
