# Focused paper: rejection as a proxy for client utility

27 November2026 (Asia/Karachi). Current submission candidate: `ASFL-IoT-Research/paper/icit2027.tex`, titled **Testing Rejection as a Proxy for Client Utility in Robust Federated Learning**. The paper asks one question: does absence of positive omission-induced rejection sensitivity rule out an accuracy cost for the same honest client? Continued-policy interaction is a reference control within that question, not a second algorithmic contribution.

## What changed scientifically

The main paper no longer attempts to combine an exclusion mechanism, a sampling theorem, a forecasting service and a defense proposal. Cost/calibration research, donor diagnostics and architecture variants remain available in the detailed source/archives. Historical failed rejection-asymmetry decisions are retained in limitations with their different estimand; reframing does not change their outcomes. The main result now leads with a prospectively specified replication of the proxy counterexample, followed by exploratory margin/learning-quality and membership diagnostics.

This is an empirical, implementation-specific contribution. Minority rejection, client influence and the distinction between binary selection and utility are not claimed invented. No assertion is made that an existing paper uses the invalid implication. The new experiment strengthens evidence and temporal separation from exploration, not first-ever algorithmic novelty.

## New prospective replication

PROXY_CONFIRMATION_PROTOCOL.md and experiments/configs/proxy_confirmation_v1.json were frozen before training. Sixteen fresh IID seed families per rule, all four known UCI-HAR cohorts, give64cases/rule and128total. Each case runs12 exhaustive omission/continuation trajectories, giving1536 continuations plus warm-up and common preparation. No replacement seeds, missing cases, optional extensions, pooling with historical seeds or changed endpoints.

The primary family event requires at least one client/cohort with horizon1–10 mean U>=.02+1e-12 and T<=1e-12. One family supplies one Bernoulli event across all24 people. One-sided97.5% exact Clopper–Pearson lower bounds per rule give at least95% simultaneous coverage conditional on the fixed data and IID allowed-seed law. The frozen engineering recurrence criterion requires BOTH lower bounds>.10. The reference is an event-frequency target, not validated harm or human-population prevalence.

| Result | BRAE | FLTrust |
|---|---:|---:|
| Completed cases |64|64|
| Families with primary event |11/16|9/16|
| One-sided97.5% lower bound |.413379|.298777|
| Frozen recurrence criterion |PASS|PASS|
| Strict client--seed counterexamples |15/384|15/384|
| Participants appearing in counterexamples |5|12|

The two rules use the SAME24 known evaluation people. Fresh seed draws do not add participants, and the family event probability is not a client-level affected fraction. Different roots/optimizers/weights prevent a defense ranking. The recurrence result does not establish a positive general mean G, demographic harm, deployment behavior or Byzantine security. No new unregistered mean-G significance claim is made.

## Targeted exploratory checks

The72-cell fixed sensitivity grid covers four accuracy references (.005,.01,.02,.05), three rejection tolerances (0,.005,.01) and all/.6/.8 full-reference-accuracy strata. Primary analysis retains everybody; strata are descriptive policy-dependent subsets. Canonical archived means are read with round-trip floats.

- At the historical .02 reference,35 BRAE and18 FLTrust counterexamples involve10 people per rule and25/32 or11/16 seed families. Strict .02+1e-12 padding leaves33/18; two BRAE counterexamples are numerical margin-boundary cases. Original counts/results remain unchanged.
- Among reference accuracy>=.8,4/527 BRAE and13/265 FLTrust observations remain counterexamples. At the larger .05 reference, counts in those strata are0/4, a retained transfer boundary. All grid values remain in analysis/proxy_robustness_v2/.
- Direct native binary-decision audit rereads161280 raw historical outcome rows. In33 strict BRAE counterexamples, affected-client decisions agree across all six omission arms at every later horizon; in23, EVERY client's later membership agrees. Fork membership differs by design, while parameter values may continue to differ. For FLTrust only two strict counterexamples have identical affected-client decisions, none identical entire-cohort membership. Its soft weights contain additional information beyond binary zero score.

These findings concern a specific sign implication, not proof that all statistics of rejection histories lack predictive information. Their existence does not require a positive population mean interaction.

## Execution and verification

All new simulation, analysis and audit commands exited0. The initial exploratory script regrouped horizon CSVs and padded the lower side of the margin, yielding58 total historical BRAE costs rather than the original57; it is preserved as proxy_robustness_v1. The authoritative v2 uses canonical time means and reports both the original strict comparison and boundary-sensitive alternatives. The first manuscript-focus audit caught a leftover forecasting sentence; its failure and correction are retained. No test or outcome was patched to force scientific passage.

Independent prospective audit passes all128cases,92160 horizon rows,101376 client-event rows,123648 keyed RNG plans and768 client--seed estimates. It regenerates the seed draws, verifies frozen source/config copies and all cohort assignments/budgets, rebuilds every primary event, checks binomial lower bounds and replays the preselected first-family/cohort0 case under EACH rule exactly. Trace/outcome/final-parameter/RNG-plan hashes and warm-up/provenance match. The separate retrospective audit reconstructs11520 horizon rows and all72 grid rows (maximum mean error2.22e-16). Final source structure/citations are checked without a TeX engine.

The two rule jobs ran concurrently with two CPU threads each. BRAE took832.51s (~13.9min), peak RSS437567488bytes (~417.30MiB); FLTrust690.56s (~11.5min), peak RSS361938944bytes (~345.17MiB). Both record zero swaps. Audit/replays took25.62s, peak RSS441778176bytes (~421.31MiB). AppleM2/8GiB sufficed; no GPU, Kaggle, new environment or dependency installation. Full scientific cost includes these checks and earlier studies, not merely the1536 continuation branches.

Commands, configs, stdout/stderr, exits, source/data freezes and checks: evidence/proxy_focus_v1/. Raw outputs: experiments/results/proxy_confirmation_{brae,fltrust}_v1/. Primary analysis/audit: analysis/proxy_confirmation_v1/ and analysis/proxy_confirmation_audit_v1/. No archived output overwritten. The exact-reference helper's internal phase name calibration selects exhaustive computation only; a dummy constant profile is unused and no forecast/statistical calibration occurs in this experiment.

## Submission state

The focused source is ready for scientific/Overleaf author review, with a supported prospective result under its stated scope. The compact draft is about2500 source words before references; this is not verification of six pages. Original baseline and immutable RC1–RC6 remain preserved. No local TeX build, duplicate research ZIP, push, upload or submission.

Remaining operational gates: user renders icit2027.tex in Overleaf and checks<=6pages including references, table/figure legibility and fonts; authors review names/affiliation/scientific interpretation and approve submission; current CMT instructions determine blind/supplement rules. Reviewers may still question contribution importance or external validity. These are honest limits of a bounded measurement paper, not reasons to manufacture a novel mechanism or add unrelated experiments. No acceptance prediction or score is inferred from the passing recurrence test.
