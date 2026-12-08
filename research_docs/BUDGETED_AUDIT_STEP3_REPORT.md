# Step3: alternatives tested, information limit verified

26 November2026. **Step3 is completed as a NO-GO decision for the original certified half-budget method. It did not pass the original advancement criterion.** The user authorized other methods; they were assessed without changing that criterion. No new training, baseline change or manuscript claim was made.

The earlier point-estimation improvement remains real in the fixed panels. The unresolved issue was whether six rather than twelve continued trajectories can supply uniformly valid95% intervals with expected halfwidth≤.02. The new work shows why that cannot be promised from the current range-only observations, and tests the proposed alternatives rather than merely restating the failed pilot.

## What was executed

Four numerical interval methods were frozen before their new performance calculations and evaluated over all20 k3 omission subsets in all192 recorded cases: improved Hoeffding–Serfling, empirical Bernstein–Serfling, finite-population-adjusted delete-one jackknife t, and an exact pseudovalue bootstrap. Group conformal calibration and exact-census fallback were separately assessed under their actual guarantees/costs. No method was tuned to evaluation errors. These are retrospective known-data comparisons, not independent confirmation or new participants.

The code enumerates15360 intervals and768 case/method summaries. It also solves192 linear programs permitting randomized intervals in a13-world submodel. Source/config/input hashes and stdout/stderr/exits are preserved in evidence/budgeted_audit_step3_v1/.

## Alternative results at the unchanged half budget

Only the original96 BRAE internal-evaluation cases and64 FLTrust transfer cases appear below. Both panels reuse UCI-HAR people; they are not independent data modalities. Coverage is exact over20 subset choices per case; means are descriptive averages over cases.

| Method | Mean coverage BRAE / FLTrust | Worst-case coverage among evaluated cases | Mean halfwidth BRAE / FLTrust | Decision |
|---|---|---|---|---|
| Improved Hoeffding–Serfling |100% /100%|100% /100%|1.0 /1.0|Valid; precision fails everywhere|
| Empirical Bernstein–Serfling |100% /100%|100% /100%|1.0 /1.0|Valid; variance term does not remove range penalty|
| Jackknife t adaptation |89.2188% /94.6094%|50% /70%|.028786 /.027846|Not a finite-case certificate; coverage/precision fail|
| Pseudovalue bootstrap |73.6979% /77.1094%|45% /50%|.010933 /.010681|Often narrow, but seriously undercovers|

Bootstrap meets the halfwidth target in88.54%/85.94% of cases; this does not rescue its failed coverage. Only8/96 BRAE and5/64 FLTrust bootstrap cases reach95% exact design coverage. Jackknife reaches that coverage in53/96 and49/64 cases. No narrower uncertified interval replaces the valid bound.

Group conformal has only eight development seed groups. The required95% finite-sample rank is ceil(9*.95)=9, beyond the eight scores, so its quantile is infinite. Clipping to the known target range produces[-2,2], not a useful interval. Treating32 dependent development cases as32 independent calibration groups, or clamping the rank to8, would make an unsupported guarantee. Even with more calibration groups, marginal coverage of a future exchangeable seed group differs from the frozen casewise promise; FLTrust shift is not assumed exchangeable with BRAE.

Census gives exact G/zero interval width, but needs twelve continued trajectories and provides0% branch savings. It passes precision by changing the cost, so it is not a pass of the original50% saving requirement.

## The substantive finding: a precise information limitation

BUDGETED_AUDIT_INFORMATION_LIMIT.md derives the following necessary condition. Under the unrestricted bounded accuracy-matrix model, a querying procedure that only observes the sampled paired columns, has expected column budget≤k and covers G at95% for every admissible matrix must have

E[halfwidth] ≥ (2/N) max(0,1−k/N−.10).

For N6,k3 this is .133333, already above the desired .02. The proof uses two alternatives changing an unobserved column, with identical query replies on paths missing that column. It allows randomized intervals and adaptive selection based only on observed columns. This is a derived application of standard indistinguishable-alternatives reasoning, not a claimed invention of that proof technique.

An independently checked13-world linear-program relaxation gives even stronger necessary mean-halfwidth bounds for the192 recorded base matrices: **.291731 to .313409** under the fixed uniform k3 design. The solver is allowed randomized intervals and free exact coverage when the modified column is observed, making the certificate deliberately optimistic. All192 primal/dual certificates validate. Maximum primal equality residual is2.17e−14; maximum duality gap is2.34e−15. These are lower bounds, not proposed deployable intervals or estimates of effect magnitude. Full matrices are used only to construct the retrospective certificates, never to set operational interval widths.

The scope matters: the proof permits arbitrary bounded counterfactual accuracy matrices. It does NOT establish that its extreme alternatives are reachable by the specific BRAE/CNN training program. Extra verified training-dynamics constraints could shrink the feasible set. It does NOT rule out different targets, marginal calibration promises or audit systems with additional observations. The statement is not “all federated auditing is impossible.”

## Verification

- Four targeted tests passed in1.64s: two-alternative construction/floor, jackknife-pseudovalue identity, conformal rank behavior and LP primal/dual constraints.
- Independent implementation reconstructed all15360 intervals, checked all192 raw inputs and primal/dual certificates, and recomputed method summary statistics.
- Forty hidden-column perturbation checks left operational estimates/intervals identical. This checks that unqueried outcomes do not leak into the supposedly budgeted intervals.
- A bounded-matrix stress example gives both jackknife and bootstrap only50% coverage. This is an admissible matrix-class counterexample, not an asserted native-CNN trajectory.
- Run4.36s wall,158908416-byte peak RSS (~151.55MiB); audit4.86s/~141.58MiB. Zero swaps; CPU only. No old test suite rerun or package installation.
- Accepted implementation and scientific histories remain untouched. All successfulRC1–RC6 archives remain immutable; no additional archive is generated. New run files are under1MiB before evidence/auditor files.

## Methodological distinctness: what is already known

| Primary source inspected | Established overlap | Boundary for this project |
|---|---|---|
| Bardenet–Maillard2015, Theorems2.4/4.3, https://arxiv.org/pdf/1309.4029, DOI10.3150/14-BEJ605 | Finite-population concentration and empirical variance-sensitive bounds | Applying these bounds is not a new method; proper constants/error allocation were used |
| Arvesen, Stanford1968 report metadata, https://statistics.stanford.edu/technical-reports/jackknifing-u-statistics; published1969 DOI10.1214/aoms/1177697287 | Jackknifing U-statistics predates this study | Our finite-population formula is an explicitly labeled exploratory adaptation; no faithful theorem reproduction is claimed from metadata-only access |
| Angelopoulos–Bates tutorial, Section1 and3.1, https://arxiv.org/html/2107.07511v6 | Finite-rank conformal calibration; marginal versus conditional coverage | Conformal terminology does not solve the original per-case certification problem |
| Gui–Barber–Ma2023, Sections2–3, https://congma1028.github.io/Publication/CMC/cmc.pdf | Conformal uncertainty for missing matrix entries | Their entry-sampling/average missing-entry coverage contract is not our block-column sampling and G interval; its guarantee cannot be imported unchanged |
| Fed-Influence, previously inspected full text, https://arxiv.org/abs/2012.10936 | Efficient client-removal influence estimation | Generic influence/sampling is prior work; no new first-ever claim follows |

The numerical prototype is not a newly validated calibration algorithm. The candidate scientific addition is a carefully scoped information boundary and observed paired-estimator variance behavior for this audit. Its publication-level distinctness remains unestablished; the new argument requires broader mathematical/prior-work critique before a novelty claim. No negative search result proves priority.

## Decision and defensible next direction

**Do not advance the current certified half-budget proposal to step4.** Trying further interval formulas under the same information model cannot defeat a necessary bound. There are three honest alternatives:

1. Retain exact paired audits as the paper's primary method, and consider the verified information-limit/variance findings as a bounded methodological observation at the later manuscript stage. Do not call this a successful certified low-cost algorithm.
2. If preserving the original guarantee is essential, obtain additional computable information that restricts unseen counterfactuals—e.g., verified training/stability or prediction-margin certificates. A bound estimated from the hidden branches would be oracle leakage; a certificate must be available without those reruns. This is a new feasibility problem, not an assumed solution.
3. Define a separately frozen marginal future-seed calibration objective, with sufficient independent seed groups and prospective validation. It changes the guarantee and cannot retroactively pass the old criterion. More groups alone do not establish useful width, cross-policy transfer or novelty.

Recommended route now is1: preserve the exact, checked scientific audit and its honest inferential boundary. Options2/3 require distinct protocols and evidence before any promise of success. Increasing cohort size only relaxes a necessary bound; it does not establish sufficient precision and is not a reason to launch an expensive grid automatically.

No supervisor permission is pending. The blocker is informational/statistical under the specified assumptions, not laptop capacity or lack of GPU. Step3 is scientifically resolved as NO-GO for this candidate; steps4–6 have not been launched. Old confirmation failures and all earlier outputs remain unchanged.

## Evidence locations

Repository: experiments/configs/budgeted_uncertainty_step3_v1.json; experiments/pilot/budgeted_uncertainty_step3.py; experiments/verification/test_budgeted_uncertainty_step3.py and audit_budgeted_step3.py; experiments/results/budgeted_uncertainty_step3_v1/{method_summary.csv,case_metrics.csv,subset_intervals.csv.gz,lp_certificates.json.gz,summary.json,manifest.json,source_snapshot/}; analysis/budgeted_step3_audit_v1/.

Workspace research_docs/: BUDGETED_AUDIT_STEP3_PROTOCOL.md; BUDGETED_AUDIT_INFORMATION_LIMIT.md; this report; evidence/budgeted_audit_step3_v1/ with exact commands, freezes, logs, exit statuses and final integrity checks. The live plan/tracker records the no-go decision; frozen snapshots retain the preregistered comparison design. No manuscript source, TeX build, upload, push or mitigation is involved.
