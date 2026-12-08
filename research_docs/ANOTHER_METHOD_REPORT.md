# Another method: prospective engineering pass with explicit limits

26 November 2026. **The v2 forecast-or-exact service passes its separately frozen engineering criteria in both rules. The old uniform fixed-case half-budget criterion remains NO-GO.** This is not a claim of new first-ever statistical theory or conference acceptance.

## Method and why it is different

Historical audit outcomes train a known-cohort predictive profile. Where development outcomes are unstable, the service always computes the full exact twelve-trajectory answer. Eligible cohorts receive a calibrated prediction only when its interval halfwidth is≤.02; otherwise they also receive exact computation. A forecast uses no counterfactual continuations and is explicitly marked FORECAST, not a measured effect. All difficult cohorts and unfavorable outcomes remain in the study and their exact computation is charged. No FL client is excluded or downweighted by this audit policy.

The guarantee concerns IID future queries on the specified fixed benchmark: per rule, at least95% overall query coverage with at least95% calibration confidence, based on59 fresh calibration cases. It is NOT uniform95% coverage for every fixed counterfactual matrix, and NOT95% conditional coverage among forecasts alone. The latter distinction is quantified in TRIAGE_AUDIT_GUARANTEE.md. Both the new promise and≥25% expected steady-state continuation saving criterion were fixed before fresh v2 outcomes. They do not retroactively change the old50% worst-case criterion.

## What was actually tried and preserved

1. Exact fork-state coalescence: all192 archived cases have six distinct omission states. No exact fork-state merging saves continuations in this preflight. Common preparation is charged; no future outcome was used to certify equality. The original shell stdout log was unexpectedly empty despite exit0/completed result; its result/hash receipt is retained rather than inventing captured resource output.
2. Calibrated partial-prefix predictor v1:238 fresh cases,59 calibration/60 validation per rule. Both rules cover60/60 validation queries; FLTrust passes the25% cost criterion with29.17% expected savings, but BRAE saves only8.33% and FAILS. Its largest calibration residual remains; no outlier was discarded or seed replaced.
3. RMS-pooled scale alternative: numerical profile fitted only on historical data and checked on v1 calibration DEVELOPMENT outcomes. BRAE's retrospective expected saving is0%; this unsuccessful development alternative was not promoted to an expensive new validation run. FLTrust's retrospective62.5% is not a prospective result.
4. Selective forecast-or-exact v2: all238 wholly fresh cases complete under a separately frozen protocol. The profile uses historical cases plus v1 CALIBRATION cases; v1 VALIDATION targets are excluded from fitting. Its data, method, query generator, profile hashes and gate are fixed before the v2 outcomes. No v1 extension or retrospective relabeling of v1 failure as success.

Both v1 and v2 use the existing declared CNN/rule formulas,2 torch threads per process, fixed known UCI-HAR people/records and honest available clients. Freshness is in random-seed/cohort/permutation queries, not in people or held-out records. Historical test accuracies are audit meta-training labels, and this reuse is explicit. In total this task executes476 fresh reference cases, not476 independent people.

## Fresh v2 validation results

|Rule|Covered queries|Forecast / exact queries|Expected continuation saving|Observed sample saving|Maximum halfwidth|RMSE of reported value|
|---|---:|---:|---:|---:|---:|---:|
|BRAE|60/60|9 / 51|25.0%|15.0%|0.010053|0.001472|
|FLTrust|59/60|38 / 22|75.0%|63.3%|0.016707|0.003904|

Expected savings use the declared equiprobable four-cohort query distribution and fixed post-calibration budgets. The realized validation sample has a different finite cohort mix; its savings are reported separately. Neither number is an overall experiment wall-time saving. Calibration and oracle validation computed complete references.

All reported intervals meet the fixed.02 engineering limit. Exact answers have zero width, and forecast intervals are never silently clipped to that limit. One FLTrust forecast misses: evaluation_048, seed1843307407, cohort3. Its true G is approximately.021205, forecast .000968, interval[-.015740,.017675]. This is also a false “below the.02 reference” decision in that case. It is retained as a present limitation, not hidden as future work. The.02 reference is operational, not validated real-world harm.

BRAE's9 forecasts all cover, while51 other queries are exact. FLTrust's37/38 forecasts cover, while22 other queries are exact. Overall coverage therefore includes exact computation; do not sell these percentages as forecast-only95% certificates. The one-sided95% validation lower limits for overall coverage are.95130 and.92336. Calibration supplies a separate theoretical tolerance statement; the FLTrust validation sample alone does not prove conditional coverage≥95%. Per-cohort and forecast-mode results are fully reported in the checked CSVs.

The per-rule calibration confidence is.951505; a conservative simultaneous two-rule lower bound is.903011, not95%. No demographic, per-client, unseen-person, arbitrary-policy or real asynchronous-deployment guarantee is established. The controlled G is a cohort mean and can mask individual effects. Forecasts are unsuitable as deterministic certificates ruling out rare harm.

## Strong baselines and novelty boundary

Post-hoc descriptive baselines use the same raw validation references; no method/profile was changed after viewing this comparison. Always-exact evaluation costs12 continuations and is exact. Always forecasting the cohort prior with global calibration is cheaper but fails the interval-width limit for BRAE. Adding a global calibrated exact fallback matches BRAE triage's coverage/error/cost. For FLTrust, that simpler globally calibrated forecast/fallback satisfies the width limit and same59/60 coverage with100% expected continuation saving on this panel, versus75% for v2; triage has lower point RMSE(.003904 versus.004768) because it measures a cohort exactly.

Thus the extra eligibility gate has NOT been shown necessary or uniformly superior. The prospective candidate passes its frozen service test, but the comparator prevents claiming a uniquely strong new algorithm. These baseline descriptions are post-hoc and need prospective confirmation before adopting a revised winning service. Standard regression, tolerance limits, selective prediction and calibrated abstention are prior methods. The supported addition is a scoped, reproducible forecast/measurement trade-off and its inferential boundaries; methodological priority remains unestablished.

Primary sources inspected include the Geifman–El-Yaniv2017 NeurIPS PDF, Sections2–3 (selective risk differs from pooled error), https://proceedings.neurips.cc/paper_files/paper/2017/file/4a8423d5e91fda00bb7e46540e2b0cf1-Paper.pdf; the Angelopoulos–Bates primary conformal tutorial; and the classical maximum-order-statistic tolerance argument derived explicitly in the protocol/proof. These are not reproduced attack/defense algorithms, and none of their established principles is claimed invented here.

## Full computation and amortization

Each version uses59*12=708 calibration continuations per rule. Every validation reference is also complete: the method's queried branches plus separately logged oracle completion total720 per rule. Across the two versions,476 exact reference cases require5712 continuation branches, plus common warm-up/preparation, source-data/profile work and independent replays. The study itself is not cheaper than running its references.

For v2 with an already available profile, branch-only calibration amortization requires236 future BRAE queries or79 FLTrust queries under the declared mixture. Including minimum purpose-built development acquisition gives984 and243 queries; actual archived branch accounting gives1070 and257. These are continuation-branch break-even counts, not all-in wall-time promises. Common training, profile acquisition, fitting/IO, failed prototypes and validation are not free. Initial fit time was not separately instrumented; the fit is independently reconstructed. Forecast arithmetic is roughly.55 microseconds in a separate20,000-call microbenchmark; seal latency and underlying training/oracle times are separately recorded.

Each238-case stage runs the two rules in parallel and takes about24 minutes of experiment wall time; the two stages therefore account for about48 minutes, excluding development, coding and checks. Maximum measured process RSS is470.05MiB, with zero process swaps. AppleM2/8GiB CPU is sufficient; no GPU/Kaggle or dependency installation was used. New outputs are scientific evidence, with no duplicate review ZIP.

## Verification and retained state

Eight targeted tests pass:4 v1 tests in6.66s,4 v2 tests in18.98s. Both complete raw-data audits pass, covering342720 horizon outcomes,376992 client-event rows and459816 RNG plans. Ten selected whole-case replays are exact (4 v1,6 v2), including parameters/outcomes and forecast-versus-exact modes. Modified sealed copies are rejected, original decisions remain unchanged after oracle completion, generators are regenerated and profiles are independently refitted. No hidden counterfactual is used to choose a reported operational answer. Raw prior errors remain available even for always-exact strata.

Accepted source/tests/results, earlier scientific cases and RC1–RC6 archives remain intact. No BRAE threshold, DATT trust state, mitigation, original confirmation criterion or manuscript source is changed. No TeX compilation, upload or push. Final integrity checks and hashes are under evidence/triage_audit_v2/.

## Deliverables and current checkpoint

Protocols/proofs: PREDICTIVE_AUDIT_PROTOCOL.md, PREDICTIVE_AUDIT_GUARANTEE.md, TRIAGE_AUDIT_PROTOCOL_V2.md, TRIAGE_AUDIT_GUARANTEE.md. Repository code/config/results: predictive_audit.py, triage_audit.py, their tests/auditors/configs, experiments/results/predictive_audit_{brae,fltrust}_v1/ and triage_audit_{brae,fltrust}_v2/. Checked analyses: predictive_audit_evaluation_v1/, predictive_audit_audit_v1/, triage_audit_evaluation_v2/, triage_audit_audit_v2/, triage_service_comparators_v2/, profile development and both unsuccessful preflights. Exact commands/logs/exits/source/query/profile fingerprints: evidence/state_aware_audit_v1/ and evidence/triage_audit_v2/.

**Checkpoint decision:** the new overall-query SERVICE engineering test passes; the original uniform casewise cheap-audit test does not. Publication-level distinctness and independent-person/protocol validation remain open, so do not mark the whole research project submission-ready or claim all step3 requirements are solved. The next scientific choice should favor the simplest supported service and clarify the measurement-versus-forecast boundary; no automatic extra seed grid or large-system claim follows. The paper remains unchanged pending evidence review.
