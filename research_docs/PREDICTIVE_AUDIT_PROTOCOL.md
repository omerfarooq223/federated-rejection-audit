# New candidate: calibrated predictive audit with exact fallback

26 November2026. User authorizes another method. This is a separate prospective test of a different coverage promise, not a rescue or pass of the failed range-only casewise half-budget criterion. All old failures/criteria remain unchanged.

## Question and guarantee

Can repeated audits of these fixed known cohorts predict the same controlled G with reliable future-query coverage and useful steady-state computation savings? Target G, CNN, data/splits, warm-up, omission assignments and continuation rules match the earlier external studies. Thread count is explicitly2 per process in this new protocol. No baseline/threshold/trust/mitigation change. No general exclusion mechanism is assumed.

The new promise is conditional on the fixed benchmark, fitted audit profile and IID future query generator: at least95% query coverage with at least95% calibration confidence. It is NOT uniformly95% coverage for every fixed bounded counterfactual matrix. Calibration adds information from separate fresh audit queries; this plus the changed promise does not contradict the previous information bound.

For each rule, use59 fresh IID calibration queries and60 fresh IID validation queries. A query draws a seed uniformly from a fixed allowed seed pool WITH REPLACEMENT, a cohort uniformly from the four fixed cohorts, and an independent uniform permutation of its six client indices. Preserve any duplicate draws under distinct trial IDs. Calibration/validation draws use the same generator distribution; no unique-seed conditioning. All random inputs are generated/frozen before outcomes. Historical seeds are excluded from the fixed pool. BRAE and FLTrust have separate calibration; no cross-rule exchangeability is assumed.

Historical128 BRAE/64 FLTrust cases are now DEVELOPMENT ONLY. Their old evaluation labels do not carry over. The fixed profile fits cohort means and clipped linear shrinkage coefficients beta_k for k2..5, then leave-one-seed-family-out residual RMS scales by cohort/budget, floor.001. Profile inputs are old complete accuracy outcomes; this is supervised audit prediction, not an unbiased per-case estimator. It reuses fixed benchmark test records across seeds and does NOT validate unseen people/records. Formula: ghat_k=mu_cohort+beta_k(Uhat_k−mu_cohort). Scales/profile are fixed before fresh calibration. Standard regression/calibration are prior tools, not claimed invented.

For each calibration query, exact twelve-trajectory evaluation gives G and all prefix predictions along its sampled permutation. Score R=max_{k=2..5}|G−ghat_k|/scale(cohort,k). Set q=max of the59 scores. For IID scores, P_cal{P_query(R≤q)≥.95}≥1−.95^59=.9515; ties can only make the inequality conservative. Marginal query coverage is at least59/60. This is the classical one-sided nonparametric order-statistic/tolerance argument, not Wilks' likelihood-ratio theorem or a new result.

At deployment, select the first prefix budget k2..5 whose q*scale≤.02. Query only those k omissions under both continuations; form [ghat_k−q*scale,ghat_k+q*scale] clipped to[-2,2]. If none qualifies, evaluate all six omissions and return exact G/zero width. The maximum calibration score protects all four prefix predictions simultaneously, so choosing k after calibration does not need another union bound. Never clip a wide approximate interval to .02; use exact fallback. Decision is sealed to disk before computing any missing validation-oracle columns.

## New engineering acceptance test, frozen before fresh outcomes

For EACH rule require: (1)59 IID calibration records and60 fixed validation records complete and audited; (2) proof/assumptions and implementation support the95/95 future-query promise; (3) every reported validation interval has halfwidth≤.02 through calibrated allocation or exact fallback; (4) observed validation coverage≥95%, with finite-sample confidence limits separately reported rather than asserting conditional coverage from a point percentage; (5) exact expected steady-state branch saving over the four equiprobable cohorts≥25%; (6) no uncharged hidden continuation in the operational audit, sealed output invariant to later oracle completion, selected exact replays and corruption checks pass. Report≥40% and≥50% savings as secondary descriptions, not replacement pass criteria.

Original50% saving with uniform casewise certification remains NO-GO regardless of this test. New savings are average over the specified query distribution, not a worst-case per-query cap. Fallback can cost twelve branches. Selection depends on fixed cohort/calibration profile, not future hidden outcomes. Forecast bias and calibration misses remain visible. No seed replacement, sample extension, score tuning or model refit after new outcomes. Failures remain; no guaranteed pass is asserted.

## Full cost accounting

Historical profile acquisition:128*12 BRAE and64*12 FLTrust branches (if not already available). Fresh calibration:59*12 branches per rule. Operational query:2k branches, maximum12. Validation oracle completion computes the missing branches AFTER the sealed audit and is separately charged to research validation; every case totals12 branches. Common training warm-up is separately timed. Record audit/oracle/model-fitting time, prediction overhead, observed/expected branch budgets, and break-even both with historical profiles already available and with cold-start acquisition included. The new study is not cheaper overall merely because deployment queries can be cheaper.

## Execution and evidence

CPU2 torch threads per rule/process, two separate processes; no GPU. Fixed pool/cohort/permutation/config/profile/source/environment hashes, raw horizon outcomes, warm-up hashes/retained sets, partition/data provenance, query ledger, sealed decisions, timing, failures and exact replays retained. No paper insertion/TeX build/push/upload/new large archive. Existing coalescence attempt failed:192 cases, no equal omission fork states; raw result retained (its shell stdout capture was empty despite a completed result/exit0, so summary/hash receipt supplies the execution record).
