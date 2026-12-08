# Scientific strengthening after review RC1

Authorized by the user's request to investigate unresolved scientific weaknesses. RC1 and all earlier evidence remain immutable. No change to the accepted implementation, BRAE thresholds, persistent trust, mitigation, upload or manuscript compilation is authorized by this plan.

The objective is a more discriminating study, not a positive result. Search and experimentation cannot exhaust every possible dataset or algorithm; the following routes cover the identified threats to interpretation with bounded CPU work.

| Priority | Weakness | Discriminating action | Interpretation/stopping rule |
|---|---|---|---|
| 1 | Random-omission control is not independent of matched swap | Derive its exact mixture; enumerate every retained donor for all 154 eligible RC1 forks | Exploratory reanalysis of existing seeds, not new replication. Report the exact identity and donor heterogeneity even if they weaken the claim |
| 2 | Focal-client effects may reflect ordinary client influence or trigger selection | New fixed-round, all-client balanced omission matrix on 48 unused seeds; six equal-count omission arms | Measure own-omission sensitivity for every client and focal-minus-other contrast. No trigger eligibility condition or replacement. No sample extension based on sign |
| 3 | Six speakers and one domain limit generality | Acquire and audit official WISDM smartphone activity data; build time-blocked disjoint windows with training-only scaling | Source, identifiers, records, boundary leakage and participant eligibility must pass before training. A valid dataset alone is not new empirical evidence |
| 4 | Generic client-influence novelty is overstated | Inspect primary Fed-Influence definitions/methods and compare the proposed endpoints | Do not claim that one-round client removal or influence measurement is new |
| 5 | Effect explanation is incomplete | Separate retention distance, cohort cutoff, cosine and client-by-client outcome responses; inspect all positive/negative cases | Do not infer a feedback cycle from a single later binary difference. Record saturation and threshold crossings |
| 6 | Comparators and population claims are too broad | Keep fixed-gradient comparison as contextual; use new evidence to decide whether a separate larger benchmark is justified | No unregistered tuning or universal performance ranking. A queued-upload study remains a separate protocol, not a silent simulator correction |

## Exact control relationship to test

At a fixed all-honest fork, let K be the retained majority cohort of size k and f the rejected target. Every matched donor arm aggregates (K minus donor) plus f. Uniform random omission from K plus f selects the natural rejection branch when f is omitted, with probability 1/(k+1), and a uniform matched donor branch otherwise. For any deterministic downstream endpoint under shared random streams,

E[Y_random_omission | fork] = Y_reject/(k+1) + k E[Y_random_swap | fork]/(k+1).

Thus the expected reject-minus-random-omission effect is k/(k+1) times reject-minus-random-swap. This is an algebraic design fact under the stated all-honest/single-rejected-target/identical-future conditions. It does not prove minority specificity, effect existence or generality. Actual one-draw control outcomes need not satisfy the expectation identity seed by seed. We will enumerate donors rather than confuse sampling variability with a new mechanism.

## Balanced omission protocol

At fixed round 10, clone the naturally trained pre-aggregation state. Each of six diagnostic arms omits exactly one client from the full six-client cohort for that one aggregation (five contributors per arm). All later rounds follow unchanged BRAE. This is an oracle diagnostic intervention, not the accepted natural policy and not a mitigation. All clients are honest and available; uniform weights isolate the shared model.

For client i and omitted client j, let Y_ij(h) be i's later rejection. Define T_i(h)=Y_ii(h)−mean_{j≠i}Y_ij(h). The primary contrast is Z=T_f−mean_{i≠f}T_i at horizon30, where f is selected by the existing training-centroid rule. A positive value means the focal client's own-omission sensitivity exceeds other clients' sensitivity under this matched-count diagnostic. No claim about demographic minorities follows. All six T values, utility, margins and horizons are retained.

Use 48 fresh seeds frozen in the config before outcomes. The unit is seed, conditional on the fixed six speakers. Report mean Z and a distribution-free 95% Hoeffding bound for its range[-2,2], plus clearly labeled exploratory paired-seed bootstrap summaries (10,000 draws, fixed analysis seed). H10 and trajectories are secondary. This is a fixed pilot, not a precision-powered general-population confirmation. No zero bootstrap spread is interpreted as proof of equivalence.

Next action: freeze configurations and code snapshots, run new formula/budget checks, execute the donor enumeration and balanced omission pilot, then update this table and the publication tracker. WISDM training requires a separate pre-outcome configuration after its data audit.

## Acquisition and pre-model pipeline update

Official WISDM archive downloaded successfully (10.8MiB compressed) and passed archive validation. The first strict per-segment split failed before model training and is preserved in `data/wisdm/features_v1/`. Timestamp audit found duplicated timestamp records and malformed/nonpositive entries; they are quarantined, not silently repaired. The revised pipeline assigns chronological splits at participant/activity timeline level before restricting windows to continuous source/time/split segments. It retains 100-sample boundary gaps, no overlapping windows, and unique retained acceleration-window hashes. The dataset audit leaves20 eligible participants under a pre-model64train/6validation/12test-window criterion. The source36 participants are not all eligible. Validation windows are held out and unused for tuning.

A separate24-seed six-participant-cohort balanced omission pilot was frozen after that data audit and before WISDM model outcomes (`wisdm_balanced_omission_v1.json`). Cohorts can overlap; seed/cohort replication is not independent new-person replication. It uses64 local windows/client,20 input features,6 activity labels, the same fixed local optimizer and the same all-client omission endpoint. No classifier result was used to revise preprocessing or eligibility.

The full AAAI2021 Fed-Influence paper is saved and inspected. Its formulation explicitly includes the later effect of removing a client at an earlier round. This narrows our contribution boundary further: one-round removal itself is prior work; our claim must concern the audited filter decisions and discriminating controls. Primary source and hash are recorded under `evidence/literature/`.

## Fixed confirmation registration

The balanced pilots are complete:48 fresh FSDD seed cases and24 WISDM seed/cohort cases. They are exploratory. FSDD's focal-minus-other own-omission mean is .23667, with a wide distribution-free pilot bound; WISDM's mean is−.00333. This difference motivates a bounded confirmation, not a general population claim.

Before its outcomes, freeze512 unused seeds shared across the two datasets (`fsdd_balanced_confirmation_v1.json`, `wisdm_balanced_confirmation_v1.json`). This is1024 dataset configurations but512 seed families, conditional on fixed data pools. All other protocol choices are unchanged from the balanced pilots. No replacement seeds or optional expansion. Resource forecast: approximately40minutes local CPU, below1GiB combined process RSS; no GPU requirement.

Primary per-domain two-sided intervals use Maurer–Pontil2009 Theorem4, affinely scaled from[0,1] to the known Z range[-2,2]. With family alpha .05 over two domains, per-domain alpha .025 gives halfwidth `sqrt(2*s²*log(160)/n) + 28*log(160)/(3*(n-1))`. Sample variance is unbiased. Decisions were fixed before outcomes: FSDD lower bound>0 supports positive conditional mean asymmetry; WISDM entire interval within[-.10,.10] supports mean equivalence at that margin. These are separate decisions; either may fail. Mean equivalence is not absence of individual client effects. Domain differences use subtraction of joint bounds, not a comparison of significance labels. Formula/source, fixed configs and hashes are recorded in `evidence/strengthening_v1/confirmation_registration.json`. No analysis of confirmatory signs or stopping decisions is made while runs are incomplete.

## Mechanism diagnostics completed

All23 original positive primary cases pass the cosine gate in both branches, and all23 reduce focal distance to the cohort median after the swap. Thirteen also increase the distance cutoff. Replacing only the recorded distance in a hybrid scalar gate crosses the boundary in19 cases; replacing only the cutoff crosses it in none. These are algebraic score diagnostics, **not** independently realizable model interventions or natural indirect effects. The shared model changes both the target model and cohort geometry. This narrows the observed endpoint mechanism to the MAD gate in these cases and prevents an unsupported cosine-mediated explanation.

The donor enumeration completes765 donor branches over all154 eligible forks, with142290 audited event rows. All archived lowest/highest/random donor final hashes match exactly in the clean environment. Exact donor-averaged mean contrast .135714 differs from the one-draw .149351. Seventeen forks are donor-sensitive,31 have positive donor-average contrasts and one has a negative donor average. The exact random-omission mean .112554 and expected policy advantage .023160 satisfy the mixture identity at every fork and horizon. Negative and donor-sensitive cases are retained.

Data interpretation clarification: WISDM split positions follow the source order within participant/activity groups. Windows themselves require increasing timestamps; records across phone sessions are not claimed to have globally ordered calendar times. The source describes1,098,207 examples, while this semicolon parser encounters1,098,208 nonempty chunks, including malformed records. This discrepancy is retained, not silently reconciled. Participant attrition for all36 source IDs, quarantines, exact duplicate counts and source/feature hashes are saved under `evidence/strengthening_v1/` and `data/wisdm/features_v2/`. Excluding16 participants through pre-model eligibility limits coverage of sparse/noisy users.
