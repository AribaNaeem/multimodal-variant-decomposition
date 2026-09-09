import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# Set strict publication-ready style and unified color palette
sns.set_theme(style="whitegrid")
plt.rcParams.update({
    'font.size': 12,
    'axes.labelsize': 14,
    'xtick.labelsize': 12,
    'ytick.labelsize': 12,
    'figure.autolayout': True,
    'axes.edgecolor': 'black',
    'axes.linewidth': 1.2
})

# Define a strict standardized color mapping for each anchor class across all figures
palette_colors = {
    'neutral': '#1f77b4',     # Muted Blue
    'interface': '#ff7f0e',   # Safety Orange
    'catalytic': '#2ca02c',   # Cooked Green
    'synonymous': '#d62728',  # Brick Red
    'nonsense': '#9467bd'     # Muted Purple
}

output_fig_dir = "gdrive_ready_bundle/04_Figures_And_Graphs"
os.makedirs(output_fig_dir, exist_ok=True)

df_master = pd.read_csv("outputs/b05_real_latent_decomposition_master.csv")

# 1. Scatter Plot (Unified Colors)
plt.figure(figsize=(9, 6))
sns.scatterplot(
    data=df_master, 
    x='z_A', 
    y='z_F', 
    hue='anchor_type', 
    style='source_dataset', 
    s=140, 
    alpha=0.85, 
    palette=palette_colors
)
plt.xlabel("Latent Abundance Loss ($z_A$)")
plt.ylabel("Latent Residual Functional Loss ($z_F$)")
plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left', frameon=True, title="Variant Properties")
plt.savefig(os.path.join(output_fig_dir, "fig1_latent_mechanism_scatter.png"), dpi=300, bbox_inches='tight')
plt.close()
print("[SUCCESS] Standardized Figure 1: Scatter Plot")

# 2. Bar Chart (Unified Colors matching Anchor Classes where applicable)
fig, ax1 = plt.subplots(figsize=(8, 5))
classes = list(palette_colors.keys())

# Filter data to match class order
means_A = df_master.groupby('anchor_type')['z_A'].mean().reindex(classes)
stds_A = df_master.groupby('anchor_type')['z_A'].std().reindex(classes)
means_F = df_master.groupby('anchor_type')['z_F'].mean().reindex(classes)
stds_F = df_master.groupby('anchor_type')['z_F'].std().reindex(classes)

x = np.arange(len(classes))
width = 0.35

ax1.bar(x - width/2, means_A, width, yerr=stds_A, capsize=5, label='Abundance Loss ($z_A$)', color='#4c72b0', edgecolor='black')
ax1.bar(x + width/2, means_F, width, yerr=stds_F, capsize=5, label='Functional Loss ($z_F$)', color='#c44e52', edgecolor='black')

ax1.set_xlabel('Structural Anchor Class')
ax1.set_ylabel('Mean Latent Loss Score')
ax1.set_xticks(x)
ax1.set_xticklabels(classes, rotation=15)
ax1.legend()
plt.savefig(os.path.join(output_fig_dir, "fig2_structural_enrichment_bars.png"), dpi=300, bbox_inches='tight')
plt.close()
print("[SUCCESS] Standardized Figure 2: Bar Chart")

# 3. Holdout Plot (Cleaned X-Axis Labels)
df_holdout = pd.read_csv("outputs/b05_real_protein_holdout_report.csv")
plt.figure(figsize=(10, 5))
x = range(len(df_holdout))
width = 0.35
plt.bar([i - width/2 for i in x], df_holdout['mae_z_A'], width, label='MAE Abundance ($z_A$)', color='#008080', edgecolor='black')
plt.bar([i + width/2 for i in x], df_holdout['mae_z_F'], width, label='MAE Function ($z_F$)', color='#e06666', edgecolor='black')
plt.xlabel('Held-Out Dataset / Protein Fold')
plt.ylabel('Mean Absolute Error (MAE)')

clean_labels = df_holdout['held_out_dataset'].str.replace("_", " ")
plt.xticks(list(x), clean_labels, rotation=15, ha='right')

plt.legend()
plt.savefig(os.path.join(output_fig_dir, "fig3_holdout_validation_mae.png"), dpi=300, bbox_inches='tight')
plt.close()
print("[SUCCESS] Standardized Figure 3: Holdout Validation Error Plot")
