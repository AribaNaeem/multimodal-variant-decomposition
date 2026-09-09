# B05 Verified Public-Source Notes

Audit date: 2026-09-10

## DETANGO

Source:
Deconvolving mutation effects on protein stability and function with disentangled protein language models.

Public source:
https://pmc.ncbi.nlm.nih.gov/articles/PMC12889624/

Verified facts:
- Multidimensional DMS datasets were assembled for 11 proteins.
- Each included functional and cellular abundance readouts for single amino-acid substitutions.
- Cellular abundance was used as a proxy associated with protein stability.
- NUDT15, PTEN, CYP2C9 and GRB2 were among the compiled datasets.
- Additional proteins came from ProteinGym v1.0.
- The study explicitly evaluates stable-but-inactive variants.

B05 collision consequence:
B05 cannot claim novelty merely from separating abundance/stability effects from functional effects.

Required residual:
- anchor-identified latent mechanism coordinates
- explicit measurement geometry
- monotone-link identification analysis
- uncertainty/compatible sets
- anchor holdout
- whole-protein holdout
- independent measured readout
- negative controls for identification assumptions

## ESMRank

Source:
ESMRank reveals a transferable axis of protein mutational constraint from overlapping variant effect assays.

Public source:
https://www.biorxiv.org/content/10.64898/2026.02.26.708185v1.full

Verified facts:
- Uses overlapping MAVE experiments.
- Aligns within-assay rankings.
- Produces an assay-agnostic within-protein mutational constraint signal.
- Uses strict protein-level partitioning.
- Reports transfer across proteins.
- Uses more than one thousand MAVE score sets in the integrated analysis.
- The resulting axis is strongly associated with structural stability-related constraints.

B05 collision consequence:
B05 cannot claim novelty merely from threshold-free ordinal integration or protein-level transfer.

Required residual:
- mechanism decomposition rather than a single constraint axis
- anchor-defined semantics
- formal identification/sharp bounds
- mechanism-specific uncertainty
- paired-readout prediction
- independent assay validation

## Audit decision

These competitors remain partial collisions rather than complete equivalence.

B05 remains viable only if its mechanism coordinates are demonstrably identifiable
or sharply bounded and provide a transferable contrast that is not reducible to the
DETANGO stability/function decomposition or the ESMRank ordinal constraint axis.

STATUS:
SOURCE/COLLISION AUDIT — PARTIALLY VERIFIED
MODELING — BLOCKED
