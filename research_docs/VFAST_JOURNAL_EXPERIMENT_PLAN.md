# VFAST journal experiment plan

8 December 2026. Target: VFAST Transactions on Software Engineering. Design
standard: write the empirical case as if it will receive a demanding Q3
methods review. Status: J02 completed with a no-go for the frozen pilot.
The prospective comparison, confirmatory parameters, and journal claims
remain pending.

**Execution update:** J00–J01 prepared the design and audited the planned
MotionSense fallback. J02 is complete as a no-go decision. The validation
quality and exact-replay checks passed, and the pilot yielded four qualifying
costs against a frozen minimum of six. J03–J06 remain open. See the
[development report](VFAST_JOURNAL_DEVELOPMENT_REPORT.md).

**Research question.** With a fixed compute budget, can server telemetry
select which federated training states to replay and recover more
client-level omission costs than binary rejection history alone?

**Starting evidence.** The conference draft documents exact BRAE trace
ambiguity on fixed UCI-HAR cohorts, conditional natural-rejection audits, and
higher retrospective ranking AP alongside worse cost MAE under joint seed and
cohort holdout. The four-fork pilot adds persistence at a later checkpoint
where validation stability was uncommon. The earlier budgeted and calibrated audits
answer a different prediction or interval question and keep their original
decisions. Use the complete matched replay as the reference for this study.

| Checkpoint | Experiment or decision | Evidence required to advance |
| --- | --- | --- |
| J00 | Lock the estimand, unit of selection, and evidence inventory. | Claim-to-run map, reuse boundary, and comparator specification. |
| J01 | Audit an independent human-activity corpus. | Provenance and permission record, deterministic splits, leakage and cohort checks. |
| J02 | Reproduce the existing path and run a development-only external pilot. | Exact replay, evaluation isolation, model quality, event counts, and cost measurements. |
| J03 | Freeze the score comparison, randomization law, and analysis. | Dated protocol, hashes, budgets, sample calculation, and sealed evaluation inputs. |
| J04 | Run the independent full-reference audit and compare triage policies. | All scheduled cases accounted for, paired results, absolute yield, and measured cost. |
| J05 | Test sensitivity and transfer without changing the primary decision. | Prespecified robustness results and explicitly bounded generalization. |
| J06 | Rebuild evidence and prepare the journal submission. | Independent reconstruction, artifact package, and journal-source claim check. |

## J00 — Define the two measurements

1. **Reference omission cost.** At a shared six-client fork, build six arms.
   Each omits a different update at the intervention, retains five equally
   weighted updates, and then uses native BRAE for the next ten rounds.
   For client `i`, `U_i` is mean held-out accuracy in the five peer-omission
   arms minus accuracy in the own-omission arm, averaged over the ten rounds.
   Retain the existing qualifying threshold of 0.02 plus the numerical
   buffer for comparability. Report the threshold as an operational reference,
   the full cost distribution, and low-count denominators. Separately keep
   positive rejection contrast, exact whole-trace equality, and trace matches
   with opposite cost labels.
2. **Unit of triage.** Choose which cohort–fork cases to replay. Select the same
   number of cases under each policy. A complete replay of one case shares all
   six branches across all six clients. Flagging fewer clients *within* an
   already replayed case reduces review workload, while omitting an entire
   case from replay can reduce training computation. Report the two budgets
   separately.

Inventory the existing data, code, case ledgers, and replay checks. Verify
that the next dataset has never been used to select the earlier paper's
findings. Review the closest work on contribution estimation, behavioural
telemetry and audit selection. Position this as empirical evaluation of a
reproducible auditing workflow.

## J01 — Prepare participants and data

**First candidate:** the UCI WISDM Smartphone and Smartwatch Activity and
Biometrics Dataset, deposited in 2019, with 51 participants in the published
description. It is a separate collection from the WISDM v1.1 activity corpus
used in the conference study. Confirm provenance and document the scope of
participant independence as a separate collection. Use phone accelerometer
signals only for the primary study. The data may support two six-client
development cohorts and up to six disjoint six-client evaluation cohorts.
Count eligible participants before fixing the design. Do not claim that
dataset metadata independently confirms cross-corpus identities.

**Fallback candidate:** MotionSense, whose authors describe 24 participants
and six activities. Consider it before any evaluation outcome is inspected,
if the first corpus fails acquisition, license, or predeclared eligibility
checks. Its recording-level split must accommodate activities with few trials.
A smaller eligible panel requires a new sample and feasibility decision.
MotionSense can instead be a separately designated replication under J05.

Before training:

- Verify the official archive, terms and citation. Keep the download and
  processed data hashes, schema, participant and segment IDs, class and split
  counts, and exclusion reasons. Use no personal attributes beyond the
  participant keys needed for partitioning.
- Use eligibility rules based on protocol completeness and available data.
  Freeze a deterministic cohort assignment by seed over eligible IDs, with
  no participant in both development and evaluation cohorts. Record unused IDs
  and the rule that assigns them to reserve status. Set eligibility and class
  mapping using collection metadata and development feasibility only.
- Split complete sessions where repeated sessions exist. For a single session
  per activity, split contiguous blocks before creating windows, leave gaps
  and verify zero shared raw samples and duplicate windows across splits.
  Report the block-based evaluation as within-session. Fit normalization and
  any learned preprocessing on training records. Keep evaluation cohort
  validation/test outcomes out of the development and scorer selection.
- Record a dataset-only feasibility report before any test replay. Official
  dataset sources: [UCI WISDM 2019](https://doi.org/10.24432/C5HK59) and
  [MotionSense](https://github.com/mmalekzadeh/motion-sense).

## J02 — Prove the implementation and measure feasibility

Rebuild a preselected historical witness and confirm that the journal
instrumentation reproduces fixed-seed model and metric hashes. Verify fork
cloning, branch-order invariance, matched minibatch sequences, eligible
update counts, uniform fork weights, and exclusion semantics. Exercise no-op
branches, all-retained/all-rejected traces and tie cases. Confirm that no
held-out accuracy, later trace value or replay result enters a prediction
input. Have an independent analysis path reconstruct costs from raw outputs.

On development participants only, run a bounded CPU smoke test and a small
fixed pilot. Select the model using development validation and freeze the
input mapping, balancing rule, CNN, warm-up checkpoint and horizon. Record
learning quality and qualifying-event counts, including zero-event cases.
Profile per-case reference runtime, peak RSS and output size. This host has
8 cores, 8 GiB RAM and about 12 GiB filesystem free at planning time.
Measure free space again before staging a batch. Size worker count and
expected output from the pilot. Use a new output tree or separate approved
storage if measured needs exceed local capacity.

An acquisition failure, unusable split, failed replay, or near-absent
development events warrants a documented feasibility decision before freezing
the external evaluation. Results from the evaluation cannot motivate a
replacement cohort, cutoff or seed count.

## J03 — Freeze the prospective policy comparison

All policies see the same pre-fork history and receive the same number of
complete replay cases. For six eligible evaluation cohorts, the proposed
primary budget is three cohort cases per seed family, with one fixed fork per
cohort. Freeze the count after the dataset audit and before training those
cases. Use the following comparisons:

- **Continuous plus binary vs. binary-only.** Fit comparable small scorers
  on the development cohort replays. Use rejection frequency and ordered
  history for binary scorers. For BRAE, continuous inputs may add signed
  distance from the MAD cutoff, cosine scores, and weight summaries available
  before the fork. Use the same prediction architecture and feature
  standardization conventions. Tune on grouped development splits only.
  A cohort score can aggregate the client scores to estimate its expected
  qualifying-count yield. Freeze the aggregation rule and common tie keys.
- **Transparent controls.** Include uniform case selection with exact
  expected capture and a rejection-frequency heuristic. Freeze the
  strongest prespecified binary comparator using development data. If a
  validation-loss score is available at audit time, evaluate it as a separate
  pre-fork comparator, charge collection cost and keep held-out labels out
  of its inputs. Report replay-all as the accuracy reference and cost ceiling.
- **Primary endpoint.** In each fresh seed family, run every policy on the
  same set of held-out cohort cases. Compare the number of qualifying client
  costs found by the two primary policies at equal case budget. A win means
  the continuous policy captures at least one additional qualifying client
  observation across the family. Ties and losses both count as nonwins.
  Test whether the probability of such a win exceeds 0.50 under the fixed
  cohort panel and seed generator, using a one-sided exact binomial test at
  0.05 with a matching lower bound. This endpoint measures the frequency of
  gains. Report capture magnitudes and losses separately.
- **Sample size.** Draw independent seed families with replacement from a
  frozen set, excluding development seeds. Retain duplicates with their own
  trial IDs. Illustratively, 40 draws give roughly 81% exact power if the
  actual win probability is 0.70. The rule requires at least 26 wins. At a
  probability of 0.65 the same design has about 57% power. Fix the planning
  effect and sample size from feasibility and resources before evaluation.
  An underpowered design is exploratory. Six held-out cohorts do not become
  independent new participant populations as seed draws increase.

Seal the cohort lists, feature definitions, models, baseline selection, tie
rules, eligibility, seed generator, hypotheses, error allocation, analysis
script, software/data hashes and output paths. For interpretation, fix a
practical gain measure separately from the test, such as absolute captured
costs per replay. Report seed-family paired magnitude summaries with
assumptions and cohort-by-cohort results. Any promotion of a secondary
endpoint to confirmatory status requires advance multiplicity control.

## J04 — Run the full reference and measure the operating cost

Seal each policy's selection from pre-fork inputs before exposing outcomes.
Complete the full reference for every scheduled case, including unselected
cases, so misses can be observed. Use identical participants, initialization,
local sampling and fork rules across policies. Verify that the policy would
select the same cases without access to the oracle columns.

Report per policy: cohort cases selected, qualifying costs captured and
missed, total qualifying costs, precision per reviewed client where
applicable, recall and zero-denominator handling. Report MAE and AP as
secondary outcomes when defined. Keep any non-completions and reason codes.
A failed reference requires repair or a frozen missingness policy, not
dropping an inconvenient seed family.

Measure wall time, CPU time, peak memory, output bytes and continuation
branches. Charge checkpointing, warm-up, telemetry collection, development
and fitting, actual replays, and independent evaluations. Log the offline
oracle work separately from what an auditor would execute under a policy.
Where possible time selected-case schedules directly under a common worker
count, with cache conditions and repeat order fixed. Report measured savings
and, if a one-time setup cost is amortized, the break-even query volume and
assumptions. Equal case budgets control comparisons between rankers. Compare
both policies to replay-everything for compute savings.

## J05 — Probe generalization without reselecting the winner

In priority order:

1. Confirm whether the external held-out panel contains missed costs, and
   archive every exact-trace class and its size. If a second collection is
   feasible, run a fixed protocol there to assess collection-level transfer.
   Sparse or absent trace matches limit what exact-trace analysis can infer.
2. Increase follow-up to 20 rounds on a separately frozen subset. Check
   sensitivity to cost thresholds, larger held-out blocks and log loss.
   Report where accuracy stabilizes using an independently configured
   validation diagnostic. Keep these analyses paired and label them as
   secondary or exploratory.
3. If needed for the journal case, evaluate the locked audit under adapted
   FLTrust or another justified aggregation rule with its own validity
   conditions. Predefine the score mapping. Keep natural BRAE rejection,
   forced omission, and native FLTrust decisions distinct.

The core journal case requires independent validation and a credible
same-budget comparison. Interpret null and mixed results as boundaries of
the method. Trim secondary work before expanding to a larger factorial grid.

## J06 — Prepare the paper and evidence

Preserve the ICIT draft, original baseline, former review packages and all
earlier frozen decisions. Keep the journal run code, configs and results
under separate journal-named paths on the research branch, with new evidence
under `research_docs/evidence/`. Regenerate tables and figures from
hash-checked outputs and replay preselected development and evaluation
cases. Supply a clean-environment replay path, author-approved data delivery,
a reporting checklist, and a claim-to-source matrix. Review the journal's
scope and formatting before drafting. Resolve any concurrent consideration
of the manuscript and cite ASFL-IoT as the precursor with clear overlap
boundaries.

Venue sources: [VFAST scope](https://vfast.org/journals/index.php/VTSE/aim),
[VFAST submission policy](https://www.vfast.org/journals/index.php/VTSE/about/submissions),
and [SCImago 2025 record](https://www.scimagojr.com/journalsearch.php?clean=0&q=21101338736&tip=sid).
