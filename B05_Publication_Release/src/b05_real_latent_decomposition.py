import os
import pandas as pd
import numpy as np

def fit_real_latent_models():
    manifest_path = "data/raw/b05_real_dataset_manifest.csv"
    if not os.path.exists(manifest_path):
        raise FileNotFoundError("Real dataset manifest not found. Run real data ingest first.")
    
    manifest = pd.read_csv(manifest_path)
    all_decomposed = []
    
    for _, row in manifest.iterrows():
        name = row['dataset_name']
        path = row['local_path']
        print(f"Processing latent decomposition for: {name} from {path}")
        
        df = pd.read_csv(path)
        
        # Determine readouts dynamically based on columns present
        if 'readout_rna' in df.columns:
            # VHL RNA/Function structure
            df['latent_abundance_loss'] = -df['readout_rna']
            df['latent_function_loss'] = -df['readout_function'] - 0.5 * df['latent_abundance_loss']
        else:
            # Abundance/Activity paired MAVE structure (PTEN, NUDT15, CYP2C9)
            df['latent_abundance_loss'] = -df['readout_abundance']
            df['latent_function_loss'] = -df['readout_activity'] - 0.5 * df['latent_abundance_loss']
            
        # Anchor calibration
        syn_mask = df['anchor_type'] == 'synonymous'
        offset_a = df.loc[syn_mask, 'latent_abundance_loss'].median() if syn_mask.any() else 0.0
        offset_f = df.loc[syn_mask, 'latent_function_loss'].median() if syn_mask.any() else 0.0
        
        df['z_A'] = np.maximum(0.0, df['latent_abundance_loss'] - offset_a)
        df['z_F'] = np.maximum(0.0, df['latent_function_loss'] - offset_f)
        df['source_dataset'] = name
        
        all_decomposed.append(df)
        
    master_df = pd.concat(all_decomposed, ignore_index=True)
    output_path = "outputs/b05_real_latent_decomposition_master.csv"
    os.makedirs("outputs", exist_ok=True)
    master_df.to_csv(output_path, index=False)
    print(f"\nMaster real latent decomposition saved to {output_path}")
    print(master_df[['source_dataset', 'variant', 'anchor_type', 'z_A', 'z_F']])

if __name__ == "__main__":
    fit_real_latent_models()
