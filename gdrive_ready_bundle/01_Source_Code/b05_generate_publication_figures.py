import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Set publication plotting style
sns.set_theme(style="whitegrid")
plt.rcParams.update({
    'font.size': 12,
    'axes.labelsize': 14,
    'axes.titlesize': 14,
    'xtick.labelsize': 12,
    'ytick.labelsize': 12,
    'figure.autolayout': True
})

output_fig_dir = "gdrive_ready_bundle/04_Figures_And_Graphs"
os.makedirs(output_fig_dir, exist_ok=True)

# 1. Fixed Figure 1: Latent Mechanism Scatter Plot with Alpha & Jitter for Clarity
master_path = "outputs/b05_real_latent_decomposition_master.csv"
if os.path.exists(master_path):
    df_master = pd.read_csv(master_path)
    
    plt.figure(figsize=(9, 6))
    sns.scatterplot(
        data=df_master, 
        x='z_A', 
        y='z_F', 
        hue='anchor_type', 
        style='source_dataset', 
        s=140, 
        alpha=0.85,
        palette='tab10'
    )
    plt.title("B05: Anchor-Identified Latent Mechanism Decomposition")
    plt.xlabel("Latent Abundance Loss ($z_A$)")
    plt.ylabel("Latent Residual Functional Loss ($z_F$)")
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left', frameon=True)
    plt.savefig(os.path.join(output_fig_dir, "fig1_latent_mechanism_scatter.png"), dpi=300, bbox_inches='tight')
    plt.close()
    print("[SUCCESS] Fixed Figure 1: Latent Mechanism Scatter Plot")

# 2. Fixed Figure 2: Structural Enrichment Bar Chart with Non-Zero Baseline Indicator
enrich_path = "outputs/b05_real_structural_enrichment_report.csv"
if os.path.exists(enrich_path):
    df_enrich = pd.read_csv(enrich_path)
    
    fig, ax1 = plt.subplots(figsize=(8, 5))
    x = range(len(df_enrich))
    width = 0.35
    
    # Add a tiny epsilon offset for zero-valued synonymous bars so they are visible as baseline markers
    z_a_vals = df_enrich['mean_z_A'].replace(0.0, 0.02)
    z_f_vals = df_enrich['mean_z_F'].replace(0.0, 0.02)
    
    ax1.bar([i - width/2 for i in x], z_a_vals, width, label='Abundance Loss ($z_A$)', color='skyblue', edgecolor='gray')
    ax1.bar([i + width/2 for i in x], z_f_vals, width, label='Functional Loss ($z_F$)', color='salmon', edgecolor='gray')
    
    ax1.set_xlabel('Structural Anchor Class')
    ax1.set_ylabel('Mean Latent Loss Score')
    ax1.set_title('B05: Mechanistic Separation Across Structural Anchor Classes')
    ax1.set_xticks(list(x))
    ax1.set_xticklabels(df_enrich['anchor_type'], rotation=15)
    ax1.legend(loc='upper right')
    
    # Annotate synonymous baseline
    ax1.text(3, 0.2, 'Baseline Anchor\n($z=0.0$)', ha='center', fontsize=10, color='darkgreen', fontweight='bold')
    
    plt.savefig(os.path.join(output_fig_dir, "fig2_structural_enrichment_bars.png"), dpi=300, bbox_inches='tight')
    plt.close()
    print("[SUCCESS] Fixed Figure 2: Structural Enrichment Bar Chart")

# 3. Verified Figure 3: Holdout Validation Error Plot
holdout_path = "outputs/b05_real_protein_holdout_report.csv"
if os.path.exists(holdout_path):
    df_holdout = pd.read_csv(holdout_path)
    
    plt.figure(figsize=(10, 5))
    x = range(len(df_holdout))
    width = 0.35
    
    plt.bar([i - width/2 for i in x], df_holdout['mae_z_A'], width, label='MAE Abundance ($z_A$)', color='teal')
    plt.bar([i + width/2 for i in x], df_holdout['mae_z_F'], width, label='MAE Function ($z_F$)', color='coral')
    
    plt.xlabel('Held-Out Dataset / Protein Fold')
    plt.ylabel('Mean Absolute Error (MAE)')
    plt.title('B05: Leave-One-Dataset-Out Generalization Error')
    plt.xticks(list(x), df_holdout['held_out_dataset'], rotation=25, ha='right')
    plt.legend()
    
    plt.savefig(os.path.join(output_fig_dir, "fig3_holdout_validation_mae.png"), dpi=300, bbox_inches='tight')
    plt.close()
    print("[SUCCESS] Verified Figure 3: Holdout Validation Error Plot")

print(f"\nAll fixed publication graphs successfully compiled and saved to {output_fig_dir}/")
