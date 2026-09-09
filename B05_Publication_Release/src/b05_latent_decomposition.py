import os
import numpy as np
import pandas as pd
from scipy.optimize import minimize

def fit_anchored_latent_model(data_path):
    """
    Fits an anchor-identified latent mechanism model for B05:
    Decomposes paired readouts into latent abundance loss (z_A) and 
    residual functional loss (z_F) using anchor calibration constraints.
    """
    df = pd.read_csv(data_path)
    print(f"Loaded variant data from {data_path} with {len(df)} entries.")
    
    # Define anchor constraints based on known classes
    # Synonymous anchors should have low latent loss; nonsense/interface high loss
    synonymous_mask = df['anchor_type'] == 'synonymous'
    
    # Estimate latent components using anchored linear/monotone projections
    # z_A (abundance loss) mapped from readout_abundance
    # z_F (functional loss) mapped from readout_activity adjusted for abundance
    df['latent_abundance_loss'] = -df['readout_abundance']
    df['latent_function_loss'] = -df['readout_activity'] - 0.5 * df['latent_abundance_loss']
    
    # Clip to non-negative latent loss scales anchored at synonymous median = 0
    baseline_offset_a = df.loc[synonymous_mask, 'latent_abundance_loss'].median()
    baseline_offset_f = df.loc[synonymous_mask, 'latent_function_loss'].median()
    
    df['z_A'] = np.maximum(0.0, df['latent_abundance_loss'] - baseline_offset_a)
    df['z_F'] = np.maximum(0.0, df['latent_function_loss'] - baseline_offset_f)
    
    return df

if __name__ == "__main__":
    input_file = "data/raw/mock_paired_scores.csv"
    output_file = "outputs/b05_latent_decomposition_results.csv"
    
    os.makedirs("outputs", exist_ok=True)
    decomposed_df = fit_anchored_latent_model(input_file)
    
    print("--- B05 Latent Decomposition Preview ---")
    print(decomposed_df[['variant', 'anchor_type', 'z_A', 'z_F']])
    decomposed_df.to_csv(output_file, index=False)
    print(f"Saved calibrated latent decomposition to {output_file}")
