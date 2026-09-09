# B05 Collision Audit

## Audit status
PRE_MODEL_AUDIT_ONLY

## Competitor 1 — DETANGO

Source:
Ding, Kerr, Li, Tu, Luo, Luo.
"Deconvolving mutation effects on protein stability and function with disentangled protein language models."
bioRxiv 2026.

Known capability:
- Separates stability-driven and function-driven mutation effects.
- Uses functional readout + cellular abundance/stability proxy.
- Benchmarked across 11 proteins.
- Includes NUDT15, PTEN and CYP2C9.
- Produces stable-but-inactive (SBI) classifications.

B05 residual target:
- No reliance on pretrained evolutionary representation as the primary identification mechanism.
- Explicit assay measurement geometry.
- Anchor-defined latent mechanism semantics.
- Identification analysis under monotone assay links.
- Compatible mechanism sets / calibrated uncertainty when point identification fails.
- Whole-protein transfer of a mechanism contrast.
- Independent measured assay/readout validation.
- Explicit negative controls for monotone-link and anchor assumptions.

Collision status:
DIRECT_PARTIAL_COLLISION

## Competitor 2 — ESMRank

Source:
"ESMRank reveals a transferable axis of protein mutational constraint from overlapping variant effect assays."
bioRxiv 2026.

Known capability:
- Integrates overlapping MAVE experiments.
- Uses within-protein ordinal information.
- Constructs an assay-agnostic mutational constraint axis.
- Uses strict protein-level partitioning.
- Demonstrates transferable prediction.

B05 residual target:
- Mechanism decomposition rather than a single mutational constraint axis.
- Explicit biological latent coordinates.
- Anchor-based identification.
- Assay-specific monotone links.
- Compatible sets / uncertainty-aware mechanism intervals.
- Independent paired-readout validation.

Collision status:
DIRECT_PARTIAL_COLLISION

## Competitor 3 — Existing quadrant analyses

Known capability:
- Divide variants into coarse categories using abundance/function thresholds.
- Can identify stable-but-inactive or abundance/function discordance.

B05 residual target:
- Threshold-free formulation.
- Formal identification rather than arbitrary quadrant cutoffs.
- Explicit uncertainty.
- Whole-protein validation.

Collision status:
PARTIAL_COLLISION

## Decision

Do not abandon B05.

The project remains viable only if the final method demonstrates that at least one
mechanism contrast is identified or sharply bounded beyond what DETANGO, ESMRank,
and quadrant methods already provide, and that this contrast transfers to a completely
held-out protein with leakage-free validation.

Required next gate:
REAL_PUBLIC_DATA_SOURCE_VERIFICATION
