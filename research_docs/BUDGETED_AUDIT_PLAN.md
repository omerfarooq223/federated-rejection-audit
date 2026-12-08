# Six-step plan: a useful audit at lower computational cost

26 November 2026. Grand question: **When do honest-client omissions alter later selection and predictive utility, and how can those effects be audited reliably and affordably?** This builds on RC6; it does not assume a general exclusion mechanism. Current methodological subquestion: **Can fewer paired counterfactual reruns recover the exhaustive audit's conclusions, with uncertainty that is both valid and informative?** The target is the specified continuation-rule interaction, not a presumed natural exclusion mechanism. User initially authorized steps 1–2 and has now authorized step3 plus alternative methods. The existing source/experimental checkpoints remain intact; this plan adds a focused research component. Do not launch steps4–6 in this task.

| Step | Work and completion condition | Status |
|---|---|---|
|1|Define exactly what is estimated, derive budgeted estimators and their valid uncertainty, and fix success/failure criteria. Separate generic sampling mathematics from any candidate research contribution.|COMPLETE; derivation and 3 targeted tests pass|
|2|Run an exhaustive offline budget/calibration pilot against the 192 existing BRAE/FLTrust cases. Measure error, coverage, decision stability and branch savings; independently verify all calculations.|COMPLETE;192-case enumeration/audit pass, scientific advancement gate NOT MET|
|3|Resolve the pilot's actual weaknesses and assess methodological distinctness. Advance only if useful uncertainty and savings survive comparison with standard sampling and compatible prior methods; otherwise stop or redesign the candidate.|EXECUTION COMPLETE; original uniform gate NO-GO; new overall-query service engineering PASS; distinctness OPEN|
|4|Validate a frozen candidate on fresh, larger-client cohorts with real rerun timings and no tuning on evaluation outcomes.|PENDING; requires 3|
|5|Check transfer across aggregation rules, learning quality and heterogeneity. Preserve negative/ambiguous cases and test failure boundaries; keep population and seed uncertainty separate.|PENDING; requires 4|
|6|Integrate only verified findings, revise the contribution claim against closest work, and prepare the venue-specific manuscript for author/Overleaf review.|PENDING; requires evidence|

## Steps1–2: fixed design

Use the existing128 BRAE and 64 FLTrust cases, each with six clients, ten horizons, and two continuation policies. These are retrospective known-data feasibility studies. A design freeze precedes calculation of the new sampling-performance endpoints; this is not an independent confirmatory validation or another 192 people. No training, baseline modification, threshold change, persistent trust, mitigation or new review archive is required.

Let A^p_ij be client i's mean accuracy over horizons1–10 after fork omission j and continuation p. Define D_ij=A^robust_ij−A^mean_ij and

G=(1/N)Σ_i[(1/(N−1))Σ_{j≠i}D_ij−D_ii].

For a uniformly chosen k-client omission subset S without replacement:

- Paired-column comparator: C_j=mean_{i≠j}D_ij−D_jj; estimate G by mean_{j∈S}C_j.
- Paired-kernel candidate: h_ij=[D_ij−D_ii+D_ji−D_jj]/2; estimate G by the mean of h_ij over unordered pairs inside S. This is a standard finite-population U-statistic construction, not a claim to invent U-statistics. Pair outcomes share clients and are not independent observations.
- Uncoupled comparator: independently sample k omissions under each continuation and subtract their corresponding policy-specific column averages. Same2k branch budget.

Both paired estimators are unbiased for this cohort's controlled G. The kernel estimator cancels arbitrary client-row offsets even at partial budgets. It does not uniformly dominate the column estimator; include an explicit counterexample. Neither is a per-client G_i estimator. Full-reference arms do not enter G: fair exhaustive cost is 12 branches, not14. Budgets k=2,3,4,5,6 cost4,6,8,10,12 continued trajectories, with caching/branch sharing; cached arithmetic time is not actual training time saved.

Known D entries lie in[-1,1], C/h in[-2,2]. From observed columns, a deterministic completion interval has center (k/N)mean(C_S), radius2(N−k)/N. Intersect it with the 95% Serfling interval for the paired-column mean; this same target confidence set is available to the kernel candidate from the same observed columns. At k=N use exact G. Uncoupled policy intervals use range[-1,1] and union-bound error .05 across the two policies, intersected with their deterministic completion intervals before differencing. Never use full-population observed ranges or variances to construct an operational interval. Report oracle quantities only as retrospective reference diagnostics.

Serfling radius for range width w is w sqrt([1−(k−1)/N]log(2/alpha)/(2k)); this is the conservative original correction, not the improved Bardenet–Maillard variant. Existing source: Bardenet and Maillard2015, https://arxiv.org/pdf/1309.4029, Section1/Serfling discussion and Theorem2.4; DOI10.3150/14-BEJ605. Standard mathematics receives attribution. Also evaluate the paired-column finite-population plug-in t interval as an explicitly uncertified diagnostic comparator; do not replace the certified interval with it.

Enumerate every subset, and every independent pair of policy subsets, at every budget. Compute exact design bias/MSE, interval coverage/halfwidth, probability of absolute error≤.01, and decisions against the descriptive±.02 reference. An interval crossing both sides is inconclusive; do not force a sign decision. Treat rounds, subsets and edges as dependent design possibilities, not extra people or seed replications.

BRAE's first eight configured seed families are development; its other24 families form an internal evaluation panel. All 16 FLTrust families form transfer evaluation. Methods, budgets and criteria are fixed for every split; no selection using evaluation output. All people/data were previously observed, so these labels do not create prospective scientific generalization.

At fixed k=3 (50% branch saving), the candidate advances only if EACH evaluation panel meets all: (a) at least80% of cases have design RMSE≤.01; (b) pooled design MSE≤half that of paired columns; (c) every case has exact design coverage≥.95; (d) at least80% of cases have expected certified interval halfwidth≤.02. Report each component even when the conjunction fails. These are engineering feasibility targets, not population harm/equivalence margins. The known-range guarantee may be much too conservative at N=6; report that failure rather than change the bounds or launch expensive training.

Preserve config, source/input hashes, stdout/stderr, exits, exact enumeration summaries, selected subset outputs, derivation and independent audit. Use CPU; no GPU. Keep RC6 and old scientific results unchanged. Stop after the first two executed steps and record the next evidence-based action.

## Execution checkpoint: steps 1–2 completed

The new estimator/uncertainty contract is in BUDGETED_AUDIT_DERIVATION.md. Three targeted tests pass. The fixed pilot completes192 cases,2880 case/budget/method summaries,21888 paired-subset outputs and 170304 independent-subset designs. Independent reconstruction checks every paired estimate/interval and all 960 independent-policy variance identities.

At k=3 (six versus twelve continued trajectories), the candidate's pooled design RMSE is .009273 in the 96-case BRAE internal evaluation and .007521 in the 64-case FLTrust transfer evaluation. It meets the fixed error criterion in 85.42%/81.25% of cases, with MSE about 91.02%/89.35% below paired-column sampling. Valid intervals cover100% of the exact sampling designs but have expected halfwidth1.0, exceeding the .02 target in every evaluation case. **Advancement fails in both panels because precision fails.** The uncertified t comparator undercovers on average; it is not used to rescue the result.

Next is step 3: establish whether useful, defensible uncertainty and a distinct contribution are achievable. No larger-cohort training is authorized by a successful point approximation alone. Stop here for this user request; steps 3–6 remain unexecuted. Detailed evidence: BUDGETED_AUDIT_STEP12_REPORT.md; experiments/results/budgeted_audit_pilot_v1/ and analysis/budgeted_audit_pilot_audit_v1/ under the repository. Frozen original plan/code/config/input hashes remain in the run snapshot; this live tracker records the outcome.

## Latest checkpoint: step3 resolved,26 November2026

The user authorized step3 and alternatives. See BUDGETED_AUDIT_STEP3_REPORT.md and BUDGETED_AUDIT_INFORMATION_LIMIT.md. Four numerical interval methods, grouped conformal and exact-census alternatives were checked without changing the gate. All192 cases/15360 intervals and192 primal–dual LP certificates audit exactly; four new tests pass. Narrow bootstrap intervals under-cover, jackknife fails casewise coverage, variance-sensitive certified bounds remain broad, conformal has insufficient seed groups/different coverage scope, and census removes the saving. None passes the original criterion.

A derived information bound gives necessary mean halfwidth≥.133333 at k3/N6 for any uniformly95%-valid interval based only on queried paired columns under the unrestricted bounded-matrix model. A checked finite-submodel LP strengthens the bound to.291731–.313409 for the recorded base matrices under the fixed design. These are not native-CNN realizability or all-FL impossibility claims. The criterion is not relaxed, no old grid extended, and no narrow uncertified interval substituted.

Step3 is COMPLETE as a NO-GO decision, not a success of the proposed certified low-cost algorithm. Recommended direction is to retain exact audits and the supported information/variance observations; a different guarantee or additional verified information requires a distinct future protocol. Steps4–6 remain unlaunched. The earlier “stop after first two” paragraphs record prior scope and are superseded only by this explicit step3 authorization. No GPU, training, paper insertion, TeX build, push or new archive.


## 26 November 2026: alternative-method execution complete

See [ANOTHER_METHOD_REPORT.md](ANOTHER_METHOD_REPORT.md), the frozen TRIAGE_AUDIT_PROTOCOL_V2.md and TRIAGE_AUDIT_GUARANTEE.md. Two separate prospective studies complete 476 fresh seed/cohort queries on the same known people: prefix forecasting v1 fails BRAE's cost gate; forecast-or-exact triage v2 passes its separately frozen overall-query service engineering gate in both rules. BRAE covers60/60 queries with25% expected/15% observed continuation saving; FLTrust covers59/60 with75% expected/63.3% observed saving. The FLTrust miss and false below-.02 decision remain visible. These are prediction intervals over the specified IID future-query mixture, not uniform casewise or forecast-mode-only95% certificates. Exact modes pay all12 continuations. Calibration, development acquisition and oracle validation costs are reported.

Eight targeted tests, both complete238-case audits and ten selected exact replays pass. Exact fork merging and pooled-scale alternatives did not solve BRAE's cost problem. A post-hoc simpler globally calibrated fallback matches BRAE and saves more FLTrust continuations; superiority and methodological novelty are unestablished. The original half-budget uniform gate remains NO-GO, including its information-bound qualifications. Step3's new service feasibility component passes; contribution adequacy remains OPEN. Steps4–6 are not automatically launched. No new-person or larger-client validation, general exclusion mechanism or submission readiness is established. Original baseline, archived results and paper remain unchanged; CPU suffices. No GPU, TeX build, push or upload.

27 November2026: prior-method review confirms generic learned FL accuracy approximation and selective prediction are prior work. Step3 distinctness remains unestablished; no superior-algorithm claim. User authorized submission preparation: checked findings are now secondary evidence in an ICIT-specific diagnostic draft (ICIT2027_READINESS.md). Steps4–5 have not been executed; step6 source integration is PARTIAL, not confirmation of the candidate or submission approval.
