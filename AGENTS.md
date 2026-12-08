# Persistent research instructions

This branch records the focused ICIT 2027 conference study of binary
rejection traces and client accuracy costs. Keep manuscript materials local.
See the [research source and evidence guide](RESEARCH_README.md).

## Provenance and baseline preservation
- Accepted reference: ASFL-IoT-Research at 98a86d7a392b0fe6a68f9818c2ae0a37c4a3b563. Preserve every tracked source file and archived result. Frozen Git bundle, source tarball and hashes are under research_docs/evidence/provenance/.
- The parent repository holds supplemental research source. The separate ASFL-IoT-Research/ checkout provides the pinned baseline.
- Never silently reconcile notebook, manuscript and package behavior. Name the entrypoint and record discrepancies. Do not add persistent trust, alter BRAE thresholds, implement mitigation, push, publish or upload materials without a later explicit instruction.
- New experiments must use new output directories. Never overwrite archived or prior run outputs. Record commands, exit codes, stdout/stderr, seeds, configuration, environment and data/partition hashes.

## Research integrity
- Distinguish manuscript claims, inspected implementation, reproduced measurements and untested hypotheses. Never fabricate results, citations, uncertainty, privacy guarantees or novelty.
- Model-mediated exclusion is UNVERIFIED. Repeated rejection alone does not prove causal amplification. No per-client BRAE-to-DATT trust feedback exists in the accepted orchestrator.
- Preserve failures and warnings; do not patch tests or choose seeds to conceal failures. Existing tests are limited evidence, not a validation of all manuscript claims.
- Gaussian parameter perturbations are not a demonstrated end-to-end DP guarantee. A formal claim requires sensitivity, clipping, adjacency, composition and accounting.
- Keep attack task labels separate from Byzantine participant identities; keep offline, admission exclusion, BRAE rejection and missing diagnostic values distinct.
- Future studies must separate training/validation/test before preprocessing and local training, fit transforms on training only, preserve source baseline as-is, and label corrected variants separately.
- Preregister primary endpoints, practical effect sizes, seed grids, horizons and exclusions before confirmatory runs. Report negative results and clustered/paired uncertainty; do not treat rounds as independent samples.

## Future implementation only after authorization
- Work in a separate experimental copy/branch. Logging-only changes require fixed-seed model and metric invariance before interventions.
- Clone model weights, local heads, staleness, DATT fleet state and RNG states; optimizer momentum is currently reset on each local call. Precompute exogenous events independently of policy-dependent RNG consumption.
- Counterfactual forced honest inclusion is an oracle diagnostic, not a deployable defense. Include matched-budget, no-attack, filter-disabled and random-exclusion controls.
- Use raw full-parameter BRAE geometry for baseline; delta geometry is an explicitly labeled ablation. Local heads are saved before filtering and are visible to the simulated server.

## Manuscript
- Keep manuscript sources, bibliographies, PDFs, and submission packages outside Git. Tie reported results to verified runs and document exploratory analyses.
