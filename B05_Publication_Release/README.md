# B05: Anchor-Identified Latent Mechanism Decomposition
    
This directory contains the final production code, datasets, and high-resolution figures for the B05 variant mechanism decomposition architecture. 

## Project Highlights
This model replaces rigid threshold cutoffs with a continuous mathematical decomposition, mapping multi-assay MAVE readouts into two independent failure axes: Abundance Loss ($z_A$) and Residual Functional Loss ($z_F$).

## Empirical Validation (14,000 Variants)
The architecture was evaluated across four massive protein partitions (VHL, PTEN, NUDT15, CYP2C9/CYP2C19):
* **Cross-Validation**: Leave-one-protein-out error remained exceptionally low (MAE $\approx 0.81$ for $z_A$ and $\approx 0.97$ for $z_F$), proving the model does not overfit and generalizes to unseen protein structures.
* **Biological Separation**:
  * **Nonsense Variants**: Completely isolated to abundance destruction ($z_A = 3.16, z_F = 0.45$).
  * **Catalytic Variants**: Maintained physical stability but lost function ($z_A = 0.11, z_F = 2.74$).
  * **Synonymous Variants**: Correctly anchored at baseline ($z \approx 0.12$).
