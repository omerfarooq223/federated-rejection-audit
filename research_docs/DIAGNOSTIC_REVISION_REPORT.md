# RC6: diagnostic validity and published-method transfer

26 November 2026. Completed follow-up authorized by “do all these things.” This is internal development/review by the authoring assistant, not an independent conference review or an acceptance guarantee. No venue is selected.

## Completed actions

1. Reframed the manuscript as **Rejection and Utility Can Diverge: A Counterfactual Audit of ASFL-IoT**. The main question is what the measurements identify. The diagnostic framing is explicitly retrospective to the early rejection studies.
2. Added a decision-impact table separating observational repetition, equal-count rejection sensitivity, observed accuracy cost, continuation interaction and entire-policy reference accuracy. Historical endpoints moved to the supplement; both failed512-seed confirmation decisions remain in the main text, unchanged.
3. Independently recomputed the existing BRAE attribution comparison:61/286 positive omission costs have nonpositive G;6/57 costs at least .02 have nonpositive G. These are post-hoc finite counterexamples, not prevalence/error rates or new confirmations.
4. Specified and executed a separate published FLTrust aggregation-core transfer. Original implementation, thresholds, old studies and RC1–RC5 are preserved. No mitigation or persistent trust was introduced.

## FLTrust protocol and fidelity

Sources: [official NDSS paper](https://www.ndss-symposium.org/wp-content/uploads/ndss2021_6C-2_24434_paper.pdf), DOI10.14722/ndss.2021.24434, and [author-linked release](https://people.duke.edu/~zg70/code/fltrust.zip), reached through the author's research page. Local PDF/ZIP hashes and review notes are in `evidence/diagnostic_transfer_v1/source_review.json`. Third-party full texts/code stay local; only source links/hashes are included in the review archive.

Printed Algorithms1/2 have an update-sign inconsistency. The release computes gradients and subtracts the aggregate. The new isolated module follows that convention, fresh ReLU cosine scores, root-norm normalization and author-code1e-9 guards. It uses mean loss, float64 server aggregation and float32 CNN parameters; these adaptations are explicit. Zero scores produce zero updates rather than an invented fallback. This is not a reproduction of published scores, the MXNet loss-sum scale, strong-convexity/IID theory or Byzantine security.

Root data:60 class-balanced training windows from development IDs1..6, disjoint from their local-development subsets and all evaluation people. No validation/test data enter training. The fixed eight-trajectory grid selects lr.1 and240 rounds, minimum two-policy mean-client validation accuracy .9055860806; gate≥.60 passes. Test predictions were unused. Root data are privileged server information, precluding a knowledge-matched comparison with BRAE.

The external config freezes16 fresh seed families, four reused six-person UCI-HAR cohorts, fixed fork241, ten subsequent horizons, fourteen arms/case, and the unique-seed conditioning correction before external outcomes. All64 cases finish. They warm with native FLTrust and share ordinary-mean fork assignments, then cross native FLTrust/plain-mean continuations. Every client remains honest, available and computing. G changes soft weights, normalization and zero support together; it is not an isolated binary-gating or natural-mediation effect. This adds algorithmic transfer, not a second population.

## Measured results

| Quantity | Fixed-panel result |
|---|---:|
| Mean G across16 seed families | .0006891707821463728 |
| Frozen conservative95% interval | [-2,2], uninformative |
| Seed-family signs |8 positive,8 negative |
| Mean U_FLTrust / U_mean |.00155322944 / .00086405865 |
| Positive T with nonpositive U |79/384 dependent pairs |
| Positive U without positive T |111/384 |
| U≥.02 without positive T |18/384 |
| Positive U with G≤0 |22/171 positive-cost pairs |
| U≥.02 with G≤0 |0/32; this BRAE counterexample does not transfer at that reference |
| Full-reference FLTrust/plain-mean continuation accuracy |.83381725865 / .85322149558 |
| Individual mean FLTrust reference accuracy range |.3141826923–.9872983871; all retained |

The primary bound remains wide; the shared helper also emits an unregistered descriptive paired-t interval, retained in raw analysis and not substituted for the primary bound. Both old512-seed decisions remain failed. No broad positive mean, equivalence, general-null, population fairness or comparative-defense claim is established.

Native zero support occurs in26/64 cases:166 warm-up and226 native continuation round records give no update. Forty-two forced-fork records have all-zero shadow scores but still perform assigned aggregation; these are not actual no-op/exclusion records. The38 cases without any native zero support still contain43 positive-T/nonpositive-U pairs,12 U≥.02 without positive T and13 positive-U/nonpositive-G pairs. This is post-hoc descriptive stratification on realized trajectories, not a causal group comparison or an exclusion rule.

## Verification and resources

- Three new tests passed in3.81s: independent NumPy formula/zero-edge cases, root/train separation and paired RNG/state checks, descent sign and absence of persistent score state. Unchanged original tests were not rerun.
- All64-case audit passed:59136 branch rows,92160 warm-up rows, source/provenance and all batch plans, score/weight/norm/budget checks. Four first-seed cohort cases replay exactly, including full CSV traces/outcomes and final hashes.
- Array and grouped estimators agree for every rejection/accuracy contrast; BRAE decision counts independently rechecked. Zero-support bookkeeping separately checked.
- Accepted SHA98a86d7a392b0fe6a68f9818c2ae0a37c4a3b563 remains HEAD on `codex/model-mediated-exclusion`. All60 tracked files checked; only the historical .gitignore differs. All18058 prior RC5 scientific payloads and every RC1–RC5 archive hash are unchanged.
- Apple M2,8-core CPU,8GiB RAM, CPU4 torch threads. External run739.59s wall/365.17MiB peak RSS, zero swaps. Development41.06s internal wall; full audit/replays78.90s/409.39MiB. No GPU/Kaggle is required for these runs.
- Initial missing-config invocation and several command working-directory routing errors are recorded; the missing-config failure log/exit remain. Guessed GitHub read routes failed before the legitimate author release was found. No scientific failures or seeds were suppressed. Final execution/test/audit exits are0.

## Evidence and commands

Paths below are under ASFL-IoT-Research unless indicated:

- Protocol: parent `research_docs/DIAGNOSTIC_TRANSFER_PROTOCOL.md`; frozen config `experiments/configs/fltrust_transfer_external_v1.json`, SHA256fc9aab417f4c59ca3b959ee3b82b954785b2581974d931c616aeb07edfcb715f.
- Module/new tests/auditor: `experiments/pilot/fltrust_transfer.py`, `experiments/verification/test_fltrust_transfer.py`, `experiments/verification/audit_fltrust_transfer.py`.
- Raw development/external: `experiments/results/fltrust_transfer_{development,external}_v1/` with manifests/source snapshots/fork states/plans/traces/outcomes. No old output directory was reused.
- Checked analysis: `analysis/fltrust_transfer_v1/`, `analysis/fltrust_transfer_audit_v1/`, `analysis/fltrust_zero_support_v1/`, `analysis/diagnostic_decisions_audit_v1/`.
- New manuscript sources: `sections/fltrust_transfer{,_details}.tex`, `sections/earlier_endpoints.tex`, `tables/diagnostic_decisions.tex`, `tables/diagnostic_transfer.tex`, `tables/transfer_participants.tex`; revised main/abstract/introduction/background/results/limitations/conclusion/artifact sources and README/BibTeX.
- Exact commands, environment, freezes, stdout/stderr and exit files: parent `research_docs/evidence/diagnostic_transfer_v1/`. Commands actually executed include new pytest, development/external CPU runs, two independent contrast estimators, all-case auditor/four replays, zero-support and preservation audits, source checker and local packaging. Final package checks are recorded separately after archive creation.

## Remaining limits and decision

The paper has a clearer contribution, a checked decision-facing interpretation and a second-method finite transfer. This is a stronger bounded audit, not guaranteed acceptance. Prior client influence and heterogeneous rejection work already exists; first-ever novelty remains unclaimed. Conservative mean uncertainty, fixed people/data, uneven learning, clean-root assumptions and the absence of real queued asynchronous arrivals remain current limitations. They are not hidden as future work. A positive population mechanism would require a different adequately powered prospective question, not extensions of these completed seed grids.

No additional batch is pending. Human authors still need to choose a venue, assess contribution fit, verify original proceedings/reference metadata, inspect page limits/rendering/anonymization in Overleaf and approve submission. No local TeX compilation, upload, push or submission was performed. RC6 is a local review artifact; final source/archive checks accompany it.

Local delivery: `submission_review_rc6/overleaf_rc6.zip` and `research_artifact_rc6.zip`. `package_manifest.json` records ZIP CRC/payload/archive hashes; `final_review_checks.json` records source equivalence, preservation and final status. No public release is made.
