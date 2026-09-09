# B05 — Threshold-Free Multi-Readout Variant Mechanism Decomposition

## Scientific objective

Derive an anchor-identified, uncertainty-aware latent decomposition of paired RNA/abundance/activity MAVE scores and prove that at least one mechanism contrast transfers to an unseen protein.

## Controlling specification

The B05 CDC-Faithful Core is controlling.

The project must not:

- replace the locked estimand;
- substitute arbitrary thresholds for identification;
- fit a rich model before the identification audit;
- use structural annotations as latent labels without explicit separation;
- use random variant splits as the sole validation;
- train on the held-out protein's structural information;
- make clinical-response claims;
- claim point identification where only a compatible set is justified.

## Current phase

Pre-model source, dataset, collision, and identifiability audit.

## Required completion components

1. B05_LOCK
2. Paired-data availability audit
3. DETANGO/ESMRank collision audit
4. Identifiability theorem / sharp bound / impossibility result
5. Reproducible mechanism algorithm
6. Synthetic calibration
7. Public-data result
8. Leakage-free whole-protein validation
9. Anchor holdout
10. Independent assay/readout validation
11. Structural/external validation
12. Negative controls
13. Robustness analysis
14. Biological restraint
15. Mechanism interval output
16. Referee/evidence package
17. B50-compatible mechanism interface

## Scientific guardrails

- Structural annotations are evaluation data unless explicitly separated.
- ClinVar is evaluation-only unless explicitly separated.
- A confidence interval is not an identified set.
- A Bayesian posterior is not a worst-case compatibility set.
- Non-identifiable mechanism coordinates must produce compatible sets or abstention.
- Whole-protein holdout is mandatory.
- Anchor holdout is mandatory.
- Independent assay/readout validation is mandatory.

## Status

PRE_MODEL_AUDIT_ONLY
