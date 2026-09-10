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
    'axes.titlesize': 14,
    'xtick.labelsize': 10,
    'ytick.labelsize': 10
})

# Plot 1: Separate Violin Plot
plt.figure(figsize=(10, 6))
sns.violinplot(
    data=df, 
    x='target_name', 
    y='rescueability_score', 
    palette='Set2',
    inner='quartile'
)
plt.title('Mechanism-Aware Rescueability Score Distributions across Protein Targets', fontweight='bold', pad=12)
plt.xlabel('Protein Target & Assay Domain', fontweight='bold')
plt.ylabel('Rescueability Score (Interval Half-Span)', fontweight='bold')
plt.tight_layout()
violin_path = plots_dir / 'b50_rescueability_distribution_violin.png'
plt.savefig(violin_path, dpi=300, bbox_inches='tight')
plt.close()

# Plot 2: Separate Scatter Plot
plt.figure(figsize=(9, 6))
sns.scatterplot(
    data=df, 
    x='lower_bound', 
    y='upper_bound', 
    hue='target_name', 
    alpha=0.6, 
    palette='deep',
    s=18
)
plt.title('Dual-Readout Mechanism Interval Bounds', fontweight='bold', pad=12)
plt.xlabel('Lower Bound (Stability / Expression)', fontweight='bold')
plt.ylabel('Upper Bound (Activity / Function)', fontweight='bold')
plt.legend(title='Protein Target', bbox_to_anchor=(1.02, 1), loc='upper left', frameon=True)
plt.tight_layout()
scatter_path = plots_dir / 'b50_interval_bounds_scatter.png'
plt.savefig(scatter_path, dpi=300, bbox_inches='tight')
plt.close()

# Update archive zip bundle
shutil.make_archive('b50_publication_package', 'zip', Path('publication_package'))
print(f'Successfully generated separate publication plots:\n1. {violin_path}\n2. {scatter_path}')
