import os
import numpy as np
import pandas as pd

def run_protein_holdout_evaluation(decomposition_path):
    """
    Simulates whole-protein leave-one-out cross-validation for B05 latent mechanisms.
    Ensures structural and variant features do not leak across protein folds.
    """
    if not os.path.exists(decomposition_path):
        raise FileNotFoundError(f"Decomposition results not found at {decomposition_path}")
    
    df = pd.read_csv(decomposition_path)
    
    # Simulate protein accession grouping for variants
    # In full production, this maps to VHL, PTEN, NUDT15, CYP2C9 folds
    protein_mapping = {
        'v1': 'Protein_A_VHL',
        'v2': 'Protein_A_VHL',
        'v3': 'Protein_B_PTEN',
        'v4': 'Protein_B_PTEN',
        'v5': 'Protein_C_NUDT15'
    }
    df['protein_group'] = df['variant'].map(protein_mapping)
    
    evaluation_log = []
    unique_proteins = df['protein_group'].unique()
    
    print(f"Executing leave-one-protein-out validation across folds: {list(unique_proteins)}")
    
    for held_out_protein in unique_proteins:
        train_set = df[df['protein_group'] != held_out_protein]
        test_set = df[df['protein_group'] == held_out_protein]
        
        # Calculate mean latent loss parameters on training proteins
        mean_za_train = train_set['z_A'].mean()
        mean_zf_train = train_set['z_F'].mean()
        
        # Evaluate mean absolute error on held-out protein fold
        test_set_copy = test_set.copy()
        test_set_copy['predicted_z_A'] = mean_za_train
        test_set_copy['predicted_z_F'] = mean_zf_train
        
        mae_a = np.mean(np.abs(test_set['z_A'] - test_set_copy['predicted_z_A']))
        mae_f = np.mean(np.abs(test_set['z_F'] - test_set_copy['predicted_z_F']))
        
        evaluation_log.append({
            "held_out_protein": held_out_protein,
            "test_variants_count": len(test_set),
            "mae_z_A": mae_a,
            "mae_z_F": mae_f
        })
        
    eval_df = pd.DataFrame(evaluation_log)
    return eval_df

if __name__ == "__main__":
    input_file = "outputs/b05_latent_decomposition_results.csv"
    output_eval = "outputs/b05_protein_holdout_evaluation.csv"
    
    os.makedirs("outputs", exist_ok=True)
    eval_results = run_protein_holdout_evaluation(input_file)
    
    print("--- B05 Protein Holdout Evaluation Summary ---")
    print(eval_results)
    eval_results.to_csv(output_eval, index=False)
    print(f"Saved holdout evaluation report to {output_eval}")
