# Alternative v2: tolerance-calibrated forecast-or-exact audit triage

26 November 2026. A distinct candidate following the retained v1 cost failure for BRAE. The pooled-scale alternative was tested only on development data and did not resolve that failure. All v1 outputs/criteria remain preserved. The original uniform fixed-case half-budget gate remains NO-GO.

## Method fixed before fresh v2 outcomes

Use the same controlled cohort-average G, datasets, known cohorts, two-thread simulation, honest/online clients, two continuation rules and 12-branch exact reference. This is a recurring-query prediction/measurement service on the fixed benchmark. It is not a new robust-FL defense or a guarantee for unseen people.

Development consists of the 128/64 historical cases plus ONLY the 59 v1 calibration queries per rule. The v1 validation targets are excluded from fitting. Fit the mean G by cohort and a leave-one-seed-family-out RMS error scale (floor .001). A cohort is eligible for forecasting only if its maximum absolute development deviation from its fitted mean is at most .02. All other cohorts ALWAYS receive exact audits. This routes computation; it does not drop clients, alter training, change BRAE or hide unfavorable cases.

For each rule, generate 59 wholly fresh calibration and 60 wholly fresh validation queries IID with replacement from a frozen pool excluding all earlier configured seeds, including v1. Draw cohorts uniformly and independent client permutations. No fresh draw is rejected because it duplicates another fresh draw. New v2 outputs have distinct directories. No v1 calibration extension, no seed replacement and no adjustment of thresholds after v2 results.

For an eligible query, the raw score is |G−mu_cohort|/scale_cohort. For a permanently exact cohort, its method score is0 because its output is exact for every calibration threshold; retain its raw prior error separately. ALL calibration cases still receive exact reference evaluation and are charged. Set q to the maximum of all 59 method scores; no score is trimmed or discarded.

Operationally, forecast mu±q*scale, clipped only to[-2,2], if the cohort is eligible and q*scale≤.02. Otherwise compute exact G using all six omissions/twelve trajectories and return a zero-width interval. A forecast uses ZERO counterfactual continuation queries and is explicitly marked FORECAST, not a measured case effect. An exact answer is marked EXACT. Seal the decision before validation-oracle completion; computing an exact answer after reporting a forecast is research verification and is separately charged.

The same maximum-order-statistic argument gives per-rule95% future-query coverage with at least1−.95^59 confidence, and marginal coverage≥59/60. This changes the guarantee from uniform coverage for every fixed matrix to a specified IID query distribution. It does not promise per-cohort/per-client conditional coverage. Calibration confidence is per rule; the conservative simultaneous two-rule bound is about90.3%, not95%. Point forecasts are biased for individual cases; accuracy and misses remain visible.

## Unchanged new-method engineering gate

Use the v1 predictive-candidate gate without weakening it: every rule has59 calibration/60 validation queries, valid95/95 tolerance reasoning, all reported halfwidths≤.02, observed validation coverage≥95%, exact expected steady-state branch saving≥25%, immutable pre-oracle decisions, all-cost accounting and selected exact replays/corruption checks. Savings≥40%/50% are secondary; the original worst-case50%-saving criterion is not passed by this method.

Report exact-versus-forecast counts and errors, cohort-wise coverage, one-sided coverage confidence limits, expected/observed savings, the actual cost of all exact/fallback/calibration/reference work, and amortization. Cold start must include the historical profile and v1-calibration development acquisitions; cumulative research cost includes failed prototypes and validation-oracle completion as well. Reusing public test records as audit meta-training data limits inference to new seeds on these fixed people/records; no unseen-data generalization claim.

## Scope and integrity

Do not represent forecasted individual query effects as measured causal conclusions. A small cohort-average G can conceal individual clients' responses. No fairness/demographic/privacy/attack-defense/novelty guarantee. Standard selective prediction, tolerance limits and calibrated abstention are prior ideas. New practical evidence can pass this protocol without proving a first-ever algorithm or conference acceptance.

CPU only; separate processes at two torch threads. Preserve configurations, source/profile/input hashes, query generator, raw outcomes/events, raw prior errors even in exact strata, sealed modes, ledgers, timing, failures and all replays. No TeX build, push/upload or duplicate review archive. Stop after evaluating the new method; do not silently replace the earlier no-go report.
