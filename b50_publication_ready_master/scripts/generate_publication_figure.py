import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import shutil

# Load data and map specific target names
df = pd.read_csv('data/processed/b05/b50_real_mechanism_intervals.csv')
df['rescueability_score'] = (df['upper_bound'] - df['lower_bound']) / 2.0

target_mapping = {
    'urn:mavedb:00000098-a-1': 'VHL\n(RNA Function)',
    'urn:mavedb:00000013-a-1': 'PTEN\n(Abundance/Activity)',
    'urn:mavedb:00000059-a-1': 'NUDT15\n(Abundance/Activity)',
    'urn:mavedb:00000095-a-1': 'CYP2C9/CYP2C19\n(Pharmacogene)'
}
df['target_name'] = df['source_dataset'].map(target_mapping)

plots_dir = Path('publication_package/results/b50/plots')
plots_dir.mkdir(parents=True, exist_ok=True)

# Set publication style
sns.set_theme(style='whitegrid')
plt.rcParams.update({
    'font.size': 11,
    'axes.labelsize': 12,
    'axes.titlesize': 13,
    'xtick.labelsize': 10,
    'ytick.labelsize': 10
})

# Create combined publication figure with subplots A and B
fig, axes = plt.subplots(nrows=2, ncols=1, figsize=(10, 11), gridspec_kw={'height_ratios': [1, 1.1]})

# Subplot A: Violin Plot
sns.violinplot(
    data=df, 
    x='target_name', 
    y='rescueability_score', 
    palette='Set2',
    inner='quartile',
    ax=axes[0]
)
axes[0].set_title('Mechanism-Aware Rescueability Score Distributions across Protein Targets', fontsize=14, fontweight='bold', pad=12)
axes[0].set_xlabel('Protein Target & Assay Domain', fontweight='bold')
axes[0].set_ylabel('Rescueability Score (Interval Half-Span)', fontweight='bold')
axes[0].text(-0.1, 1.05, 'A', transform=axes[0].transAxes, fontsize=16, fontweight='bold', va='top', ha='right')

# Subplot B: Scatter Plot
sns.scatterplot(
    data=df, 
    x='lower_bound', 
    y='upper_bound', 
    hue='target_name', 
    alpha=0.6, 
    palette='deep',
    s=18,
    ax=axes[1]
)
axes[1].set_title('Dual-Readout Mechanism Interval Bounds', fontsize=14, fontweight='bold', pad=12)
axes[1].set_xlabel('Lower Bound (Stability / Expression)', fontweight='bold')
axes[1].set_ylabel('Upper Bound (Activity / Function)', fontweight='bold')
axes[1].legend(title='Protein Target', bbox_to_anchor=(1.02, 1), loc='upper left', frameon=True)
axes[1].text(-0.1, 1.05, 'B', transform=axes[1].transAxes, fontsize=16, fontweight='bold', va='top', ha='right')

plt.tight_layout()
combined_plot_path = plots_dir / 'combined_b50_publication_figure.png'
plt.savefig(combined_plot_path, dpi=300, bbox_inches='tight')
plt.close()

# Update archive zip bundle
shutil.make_archive('b50_publication_package', 'zip', Path('publication_package'))
print(f'Combined multi-panel publication figure successfully saved to {combined_plot_path}')
