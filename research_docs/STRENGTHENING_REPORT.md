# Scientific strengthening after RC1

Completed 25 November 2026. RC1 remains immutable. The revised working title is **Auditing Model-Mediated Rejection of Honest Atypical Clients in ASFL-IoT**. Atypicality is defined from training features, not demographic membership.

The study has substantially better controls, broader data and stronger verification. **The new conservative confirmation does not establish a positive mean speaker asymmetry or smartphone mean equivalence.** No additional seeds, favorable endpoints or narrower post-hoc intervals were used to rescue those decisions.

## Fixed confirmation results

512 fresh seeds were shared across two dataset settings:1,024 configurations, 512 seed families. All cases completed with exit 0. Each diagnostic omits one of six clients at fixed round 10, retains five contributors, and follows unchanged BRAE for 30 more rounds. The primary contrast compares focal own-omission sensitivity with the mean sensitivity of the other five clients. It is distinct from the earlier natural-trigger comparison.

| Dataset | Positive / zero / negative contrasts | Mean | Conservative joint interval | Frozen decision |
|---|---:|---:|---:|---|
| FSDD, six fixed speakers |130 / 326 / 56|.12484375|[−.01134968,.26103718]|Positive-mean criterion **not met** |
| WISDM, cohorts from 20 eligible users |28 / 441 / 43|.01406250|[−.09857816,.12670316]|Mean-equivalence within ±.10 **not met** |

The interval for the difference between protocol means is[−.13805284,.35961534]; it does not establish a domain difference. Means of absolute contrasts are .1509375 and .03640625. Focal own-omission accuracy changes average−.0869141 and−.0080902 respectively, descriptive quantities rather than alternative confirmation endpoints. Individual responses remain heterogeneous even when means are small.

Intervals use the preregistered two-sided empirical Bernstein formula, with error .025 per domain. A documented amendment before outcome analysis accounts for drawing distinct seeds: the all-distinct probability is .9999390859 and the adjusted IID error is .02499847715. It only widens bounds. Both registered nominal and corrected intervals are retained; both give the same failed decisions. No seed, horizon, margin or model setting changed. The shared-seed and fixed-data interpretation is explicit; these are not 1,024 independent people.

## What became stronger

1. **Control validity:** 765 donor branches exhaust all 154 earlier eligible forks. The exact donor-averaged contrast is .1357143, with 31 positive donor averages and one negative. Seventeen forks are donor-sensitive. Random omission is exactly a mixture of natural rejection and donor swaps under the current all-honest conditions; its expected contrast is .1125541. Its expected advantage relative to a forced swap is .0231602. A one-draw comparison cannot independently prove minority specificity. All original donor-swap model hashes match in the clean environment.
2. **Mechanism specificity:** all 23 original positive cases pass cosine in both branches and reduce distance to the cohort median. Scalar distance substitution crosses the gate in 19 cases, but actual filter-input recombinations give a different account: focal upload alone suffices in zero, peer uploads alone in one, and 22 respond only to joint substitutions among the recorded inputs. Reference substitution has no decision effect across 1,232 combinations in 154 cases. Eleven zero-joint cases contain nonzero single substitutions. These are controlled software-input sensitivities, not natural mediation effects or guaranteed realizable trajectories.
3. **A symmetric diagnostic:** 48 fresh speaker pilot cases compare every client at a fixed fork, with identical five-client aggregation counts and no rejection-trigger selection. The pilot mean .23667 is smaller in fresh confirmation (.12484), limiting extrapolation from that pilot. Oracle interventions do not become a deployable defense.
4. **A smartphone benchmark:** official WISDM data yielded 3,885 nonoverlapping unique windows and 20 eligible participants from 36 source IDs. A 24-case pilot and 512-case confirmation use disjoint source-order train/validation/test blocks, training-only scaling and no validation-based tuning. Both observed populations and attrition are recorded. These are known-user laboratory recordings, not an unseen-person deployment study.
5. **Closer literature:** primary Fed-Influence already formulates later effects of one-round client removal. FedVal's server-validation approach and the previously reviewed robust/tail-aware work further limit novelty claims. The paper makes no claim to invent generic client influence, minority exclusion or a new defense.
6. **Reproducibility:** complete new trace audits cover 1,365,426 client-round records across donor enumeration, pilots and confirmation (dependent records, not sample units). Both 512-case confirmation audits pass; first configured seeds replay exactly, with age-only model invariance. Seven new unique formula/control tests pass. Accepted code, tests and archived results are unchanged.

## Dataset and execution issues retained

- The first WISDM pipeline split every short sensor segment independently and failed eligibility before any model training. It remains under `data/wisdm/features_v1/`. Revision2 assigns source-order participant/activity blocks before segment-restricted windowing; this is a data-structure correction, not classifier tuning.
- 24,579 malformed/nonpositive entries and 100,115 duplicate-timestamp records are quarantined. Every retained window has increasing internal timestamps and 100 contiguous source records. Rebuilding features is bitwise exact; windows share no source records or acceleration hashes. Source documentation reports 1,098,207 examples, while this semicolon parser encounters 1,098,208 nonempty chunks including malformed records. No equality is fabricated.
- Eligibility excludes 16 source participants. Phone sessions do not provide a validated global calendar-time order. Neither limitation is hidden by calling this a deployment or new-person study.
- The inherited `secondary_endpoints` configuration text includes old availability-study descriptions. The frozen `inference` blocks, explicit balanced entrypoint and registration define the actual new endpoints. This unused legacy metadata is identified in `active_protocol_resolution.json`; frozen configurations were not silently edited.
- An initial primary-statistics PDF download timed out; the official COLT copy subsequently validated. The theorem and two-sided/affine/conditioning calculations were checked.
- Expanded source checks first caught an interval-format literal mismatch, then an accidentally spaced citation key. Both failed outputs remain; the citation/source formatting was fixed and the final source check passes with 16 citations and no unresolved includes, labels or markers. No scientific values were changed.

## Computational resources and commands

Apple M2 laptop, 8 CPU cores, 8 GiB RAM; CPU only. FSDD confirmation: 2,051.81 s wall, 372,080,640 bytes peak RSS (354.84MiB). WISDM confirmation: 1,426.22 s, 371,294,208 bytes (354.09MiB), running concurrently. No GPU/Kaggle intervention was needed. These are local execution measurements, not isolated algorithm-speed comparisons.

Principal executed entrypoints, from the clone using `../.venv-research-clean-py312/bin/python`:

```sh
python -m pytest experiments/verification/test_omission.py -q
python -m pytest experiments/verification/test_bernstein.py -q
python experiments/pilot/omission.py --mode donors --config experiments/configs/fsdd_exhaustive_donors_v1.json --out experiments/results/fsdd_exhaustive_donors_v1
python experiments/pilot/omission.py --mode balanced --config experiments/configs/fsdd_balanced_omission_v1.json --out experiments/results/fsdd_balanced_omission_v1
python experiments/pilot/wisdm.py --source data/wisdm/source.tar.gz --out data/wisdm/features_v2
python experiments/pilot/omission.py --mode balanced --config experiments/configs/wisdm_balanced_omission_v1.json --out experiments/results/wisdm_balanced_omission_v1
python experiments/pilot/filter_input_factorial.py
python experiments/pilot/omission.py --mode balanced --config experiments/configs/fsdd_balanced_confirmation_v1.json --out experiments/results/fsdd_balanced_confirmation_v1
python experiments/pilot/omission.py --mode balanced --config experiments/configs/wisdm_balanced_confirmation_v1.json --out experiments/results/wisdm_balanced_confirmation_v1
python -m analysis.run_confirmation_review
python -m analysis.update_strengthened_paper
```

Actual commands, interpreter, configs, package versions, source hashes, raw outcomes, stdout/stderr, resource logs and exit codes are saved in each run and `evidence/strengthening_v1/`. The finite-seed conditioning amendment and unchanged registration are separate files. Failed and negative outcomes are preserved.

## Scientific and submission judgment

The strongest defensible paper is now an implementation-grounded measurement and falsification study. It distinguishes static rejection, natural-trigger effects, balanced omission asymmetry and cohort-relative input interactions. **It does not establish the originally proposed broad mechanism or its prevalence.** The new primary criteria remain unmet, and the generic influence concept is prior work. More experiments have not automatically made the original positive claim publishable.

A new seed batch merely to cross a confidence threshold is inappropriate under the fixed stopping rule. Any next scientific phase should first define a materially new question: independent participant populations, architecture/local-budget sensitivity, prespecified atypicality alternatives, or actual delayed-upload semantics. Such a phase needs its own frozen design and cannot be presented as a repair of this confirmation. No persistent trust, mitigation or threshold change is needed to report the current findings.

The revised source is ready for critique as a bounded mixed-results audit. Venue/contribution fit, the authors' scientific review, original-paper proceedings metadata and Overleaf rendering/page limits remain unresolved. No local manuscript build, upload, push or submission occurred. RC2 is a local review snapshot, not a public release or submission approval.


Local RC2 deliverables are `submission_review_rc2/overleaf_rc2.zip` and `research_artifact_rc2.zip`, with sibling SHA-256/CRC/per-file checks. RC1 is preserved. The author-provided manuscript/proposal references remain historical, and the requested WISDM source-paper citation is included. Only standalone scientific figures were generated/inspected; no manuscript build occurred.
