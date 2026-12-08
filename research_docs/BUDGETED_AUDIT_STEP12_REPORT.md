# Budgeted audit: steps 1–2 execution report

26 November 2026. Plan: BUDGETED_AUDIT_PLAN.md. This is a retrospective feasibility study of a complementary audit method, not a new confirmation of general exclusion, a defense or an established novelty claim. The six-step plan's first two steps are complete; the method's advancement gate did not pass.

## Step 1: mathematical contract and fixed design

Defined the cohort-average continuation interaction G from the paired accuracy matrix. Derived two unbiased budgeted estimators: a simple paired-column sample and a within-client symmetric-pair/U-statistic candidate. The latter cancels arbitrary client-row offsets; an explicit counterexample proves it can still have higher variance. Standard sampling/U-statistic identities are not claimed as inventions. The candidate does not estimate every individual client's G_i.

A sampled omission subset of k clients requires 2k continued trajectories, because both continuation policies share the omission assignments. For six clients, exact G costs 12 branches; optional full-reference arms are unnecessary for this target. The study compares paired columns, paired kernels and independently sampled policy columns at identical budgets k=2–6. It never treats the kernel's dependent edges as extra independent samples.

Valid design confidence sets intersect a known-range Serfling interval with a deterministic completion interval based only on observed columns. The two paired estimators use the same observation set/target confidence set; it need not be centered on the kernel point estimate. Independent-policy intervals use an explicit union bound. No full-data range or variance leaks into those operational bounds. A plug-in t interval is retained only as an uncertified comparator. Mathematical details and primary-source attribution: BUDGETED_AUDIT_DERIVATION.md.

Frozen before calculating the new sampling-performance endpoints:192 raw-input hashes, code/config/derivation/plan snapshots, budgets, split and success criteria. The first eight BRAE seed families are development; the remaining 24 are internal evaluation; all 16 FLTrust families supply transfer evaluation. These are previously observed people/data, not a fresh confirmatory sample. Both panels use UCI-HAR; the domain keys in the output name aggregation-rule panels, not two independent datasets.

## Step 2: executed exact budget/calibration pilot

All 128 BRAE and 64 FLTrust cases completed offline. Every subset at each budget was evaluated, including the Cartesian products for independent-policy sampling. Outputs include 2880 case/budget/method summaries,21888 paired estimate/interval rows and 170304 uncoupled designs. There are 10944 paired designs per estimator; they are enumeration possibilities, not new training runs or independent replications.

At the frozen k=3 budget, six continued trajectories replace the exhaustive twelve. This is 50% nominal branch saving, not a measured50% training-time speedup: no model was trained in this pilot.

| Internal evaluation quantity | BRAE,96 cases | FLTrust,64 cases |
|---|---:|---:|
| Paired-kernel pooled design RMSE |.009273|.007521|
| Paired-column pooled design RMSE |.030945|.023051|
| Independent-policy pooled design RMSE |.136240|.116856|
| Cases with kernel design RMSE≤.01 |82/96 (85.42%)|52/64 (81.25%)|
| Kernel MSE / paired-column MSE |.089798|.106457|
| Minimum exact design coverage of certified set |100%|100%|
| Mean certified halfwidth |1.0|1.0|
| Cases meeting expected halfwidth≤.02 |0/96|0/64|
| Mean design coverage of uncertified column t interval |88.75%|91.953125%|

The paired kernel meets the fixed point-error, relative-MSE and coverage requirements. **It fails the required informative-precision criterion in both panels.** A wide set can cover the truth while supplying no useful decision. Every certified k=3 decision is inconclusive against the±.02 descriptive reference. The t comparator's undercoverage demonstrates why its narrower interval is not substituted for a valid guarantee. All methods reach exact evaluation at k=6; their full budget curves are preserved.

The study demonstrates a finite-case point-estimation benefit, approximately91.02%/89.35% lower MSE than paired columns at this budget. It does not establish universal variance dominance, useful certified low-cost auditing, large-system scalability, population validity or a first-ever method. Poor or zero-support original cases remain included; no old seed grid or confirmation criterion is changed.

## Verification and computation

- Three new targeted tests passed in 1.94s: unbiasedness/finite-population variance, row-offset invariance and a variance-dominance counterexample, bounded completion/interval/census behavior. Unchanged original tests were not rerun.
- Independent auditor passed all 192 raw-matrix reconstructions,2880 summaries,21888 paired point/interval reconstructions and 960 independent-policy variance identities. It recomputes the frozen conjunction rather than hard-coding a favorable decision.
- Maximum absolute enumeration bias is 1.658e−16, numerical rounding scale. Every raw-input hash matches the frozen inventory.
- CPU pilot 2.92s wall,153976832-byte peak RSS (146.84MiB), zero swaps. NumPy/BLAS threads limited; no GPU, model training, dependency installation or TeX compilation. Code avoids generating interpreter/test caches. Run output is about 1.3MiB; no new review ZIP is created.
- Accepted implementation, raw prior experiments and RC1–RC6 archives remain preserved. The post-RC6 live tracker/docs are intentionally updated; historical source/config snapshots remain unchanged.

## Files and reproducible execution

Under research_docs/: BUDGETED_AUDIT_PLAN.md, BUDGETED_AUDIT_DERIVATION.md, this report and evidence/budgeted_audit_v1/{freeze.json,commands.json,tests.log,pilot.log,audit.log,exit files,final_integrity_checks.json}.

Under ASFL-IoT-Research/: experiments/pilot/budgeted_audit.py; experiments/configs/budgeted_audit_pilot_v1.json; experiments/verification/test_budgeted_audit.py and audit_budgeted_audit.py; experiments/results/budgeted_audit_pilot_v1/; analysis/budgeted_audit_pilot_audit_v1/.

Exact executed commands, environment/package versions, source/input/config hashes and stdout/stderr are recorded. Replaying a study must use a new output directory. No manuscript findings were inserted and no baseline/test source was changed.

## Next checkpoint

Step 3 must resolve whether informative uncertainty is achievable under defensible assumptions and whether the method has a distinct contribution over standard sampling/client influence. The point-estimation result warrants investigation but does not authorize claiming success or launching the larger-cohort stage. If useful uncertainty or methodological distinctness cannot be established, stop/redesign this candidate. Steps3–6 have not been executed in this request. No human or GPU intervention is needed for the completed steps.

Post-pilot structural check: a bounded-outcome matrix can have identical observed three columns under two different completions whose G values are−1 and+1. This verifies that the range-only deterministic completion bound can genuinely require halfwidth1. It does not prove that both completions are reachable in the native CNN training system, or that every possible95% interval must be that wide. The certificate is in analysis/budgeted_audit_pilot_audit_v1/completion_bound_certificate.json; it is an explicitly post-pilot analytic check, not a new primary result or a changed bound.
