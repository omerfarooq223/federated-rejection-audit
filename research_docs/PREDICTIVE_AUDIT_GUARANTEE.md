# Predictive audit guarantee and accounting boundary

26 November2026. This is a classical order-statistic tolerance/conformal construction applied to a fixed learned audit predictor, not a new general calibration theorem. It changes the guarantee from the failed uniform fixed-case interval. No natural exclusion mechanism, privacy guarantee or population fairness claim follows.

Let Q be the specified IID distribution of allowed seed, one of four known cohorts and a six-client permutation, conditional on the fixed corpus/environment/profile. For budget k2..5, the frozen profile maps observed paired columns to f_k; positive scales s_k are learned only from historical development cases. For a query X with exact controlled target G(X), define R(X)=max_k |G(X)−f_k(X)|/s_k(X). For59 independent calibration queries, q=max_i R(X_i).

Writing F(r)=P_Q(R(X)≤r), the maximum order statistic satisfies

P_cal{F(q)<.95}≤.95^59<.05.

For continuous scores the probability is exact; atoms/ties can make it conservative. Thus, with probability at least1−.95^59≈.9515 over calibration, at least95% of independent future queries satisfy R≤q. Exchangeability also gives marginal future-query coverage at least59/60. These are different probability statements; neither asserts that every fixed case is covered.

If R≤q, all four prefix intervals [f_k−qs_k,f_k+qs_k] contain G simultaneously. Therefore choosing the first acceptable k after calibration, or otherwise using exact k6 fallback, preserves the preceding guarantees. Clipping only to the known target range[-2,2] cannot remove the true G. A wide approximate interval is never clipped to the .02 engineering target. Fallback returns the actually computed exact answer. The source obtains the estimate only from the queried columns and seals its output before any missing validation-reference computation.

The59 calibration scores are one per IID seed/cohort/permutation query. Dependent edges, horizons and potential prefix choices are not extra calibration samples. Separate calibrators are used for BRAE and FLTrust. Per-rule calibration confidence is≥.9515; a conservative simultaneous two-rule bound is1−2*.95^59≈.9030, NOT95%. No exchangeability across aggregation rules or new people is assumed.

Profiles reuse historical outcomes on the same test records as audit meta-training data. New calibration/validation queries hold out random seeds, not people, recording blocks or labels. Inference is conditional on that known benchmark. A changed training protocol, cohort population or dataset requires justification/recalibration. The 2-thread fresh experiment is explicitly specified; no equivalence to every older4-thread tensor is silently asserted.

## Validation and cost interpretation

Sixty fresh validation queries per rule measure empirical coverage. A one-sided Clopper–Pearson lower limit for coverage conditional on the realized calibrator is also reported. A point percentage is not itself proof that conditional coverage≥95%. The theoretical tolerance guarantee and finite validation uncertainty are reported separately. Cohort-level coverage is descriptive; the pooled tolerance guarantee does not provide per-cohort or per-client validity.

Given q and a profile, each known cohort has a predetermined acceptable budget k_c (or6). With equiprobable cohorts, expected branch saving is exactly1−(Σ_c k_c)/(4*6). It is a distribution-specific steady-state expectation, not guaranteed50% saving on every case. Research validation runs complete the unqueried branches after sealing, and calibration needs exact targets; all of that work is charged.

For the profile, a purpose-built cold start needs at least128*12 or64*12 historical continuation branches. The actual archived studies also used two full-reference arms, i.e.128*14 or64*14 branches, plus earlier development work. Both the minimum target-specific and actual archived branch costs should be distinguished. Fresh calibration adds59*12 branches per rule. Common warm-up, data preparation, fitting, prediction/sealing overhead and validation-oracle work are not claimed free. Report break-even future-query counts under an already-available profile and under cold-start acquisition; no universal all-in speedup is asserted.

Sources: classical nonparametric tolerance limits (Wilks1941, DOI10.1214/aoms/1177731788; primary publisher metadata was reached but its page is iframe-only); primary technical study “Wilks’ formula applied to computational tools: A practical discussion and verification,” https://www.sciencedirect.com/science/article/am/pii/S0306454919302543, sample-size table59 for one-sided95/95 (publisher full-text request later returned403; no algorithm reproduction is claimed); Angelopoulos–Bates primary tutorial https://arxiv.org/html/2107.07511v6 for conformal finite-rank/marginal distinctions. The exact maximum-score probability above is derived directly, so the guarantee does not depend on an uninspected implementation or a recalled numerical constant.
