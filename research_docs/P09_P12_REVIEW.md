# P09–P12 execution and review record

25 November 2026. This review concerns the bounded implementation-audit paper, **Auditing Model-Mediated Rejection of Honest Minority Clients in ASFL-IoT**. The human authors retain final approval. No GPU, mitigation, persistent trust, threshold change, push, upload or local manuscript build was used.

## P09: prospective precision, with availability explicit

The earlier fixed 29-seed criterion remains a non-pass: 58 cases, 57 triggers, one no-trigger condition; 29 positive and 256 zero observed contrasts. There was no imputation, replacement seed or retrospective repair.

A separate availability-aware protocol was frozen before outcomes in `experiments/configs/fsdd_availability_confirmation_v1.json`, SHA-256 `293dfa4038e8fcd928c2f3ee50423d0ff56abd80da954f05ed7299b6045845ff`. It fixes 160 unused pseudorandom seeds, uniform weights, trigger search10–20, horizon30 and seven arms. The primary quantity is rejection-minus-random-swap at horizon30 conditional on an eligible trigger in the fixed six-speaker cohort. Trigger probability is reported over all160 seeds. No-trigger contrasts remain undefined.

The batch exited0: **154 triggers, six no-trigger outcomes**. Primary signs: **23 positive,131 zero,0 negative**; mean **.14935065**, conservative95% interval **[.06289031,.22541162]**, width **.16252131**, meeting the prospectively fixed width≤.20 criterion. This is not an equivalence test at .10. Trigger probability .9625, exact95% interval [.92016789,.98611592]. Seed-level independence is assumed conditional on the fixed cohort; neither rounds nor arms are independent sample units.

Secondary family-adjusted intervals across five arms are generated in `paper/tables/confirmation.tex`. The primary random-swap focal-accuracy change is +.0846753 (seed SD .153560; range−.04 to+.54), a descriptive fixed-cohort quantity. The exploratory paired random-swap advantage over random omission is .0389610, interval[-.0157447,.0898404]; inclusion minus random omission has mean0, interval[-.0719543,.0719543]. **Minority-target specificity beyond generic random omission remains unresolved.**

All160 traces were checked for geometry, weights and ages. All23 positive primary cases have a nonzero immediate model change and an age-only perturbation leaves the next uniform-weight model exact. Shams agree; a selected positive case replays exactly. Analysis checks200508 branch rows plus warm-up records. Statistical formula tests: final3passed; the first attempt had1failed/2passed because the coverage-test probability vector contained a tiny negative floating residual. The test fixture was corrected by nonnegative normalization; the interval implementation, experiment, seeds and frozen criterion were unchanged. Both logs remain.

Evidence: repository `analysis/fsdd_availability_confirmation_v1/`, `analysis/fsdd_confirmation_audit_v1/`, raw `experiments/results/fsdd_availability_confirmation_v1/`, logs/resources and frozen source snapshots. Resource use:1195.57seconds wall,336.61MiB peak RSS, zero process swaps. The approximate15minute forecast was exceeded; the actual measured runtime is retained.

## P07/P10: closest methods and compatible numerical comparisons

The public institutional download now provides the full27-page ConTaFL paper. Title/DOI checked; SectionIV A–E, equations1–14, Algorithm1 and SectionV's data/proxy/noise setup reviewed. It requires unlabeled auxiliary data, uncertainty/representation reliability, distillation and persistent rehabilitation. Implementing its full defense would exceed this no-mitigation/no-persistent-trust scope. Singh2023's defenses and DeMoA's fresh/cached momentum are also distinguished explicitly. Full-method access is resolved; first-ever novelty or acceptance is not asserted.

A distinct fixed common-gradient benchmark ran50cases:5seeds×2threats×5methods. Algorithms1–2 from History2021 and Bucketing2022 supply centered clipping/worker momentum and bucketed median/worker momentum. Mean, median and an explicitly labeled BRAE model adapter are references. Six clients,100steps, batch32,600client gradients per run. Identical initial states, partitions and batches were checked. Zero initial momenta; normalized beta=.9, step=.1; clipping radius10 with previous center, one iteration; random pair buckets. Parameters were frozen before outcomes and were not tuned on test results.

The attack replaces fixed client5's message with−10times the honest mean; focal client0 is always honest. It is not the accepted full-model−3attack. Non-filtering methods have undefined rejection statistics, not zero rejection. Four formula/parameter tests passed; all50 saved final hashes and trajectories verified. Means and paired seed differences are saved. Runtime11.72seconds,317.78MiB peak RSS. These are algorithm-core adaptations on a common gradient protocol, not reproductions of published scores, convergence guarantees or the accepted multi-epoch pipeline.

Honest global/focal accuracy: mean and clipping .59267/.600; median .544/.412; bucketed median .564/.436; BRAE adapter .56867/.192. Message attack: mean .100/.100; clipping .05733/.084; median .420/.252; bucketed median .40533/.328; BRAE adapter .55733/.268. SDs and worst-speaker scores appear in the generated table. A norm bound verifies clipping is inactive in the honest runs; its attack failure is retained. This does not justify a general algorithm ranking.

## P11: clean replay and immutable artifact

Acceptance criteria were frozen before clean execution in `evidence/clean_replay_v1/acceptance.json`. A separate Python3.12 environment fetches exact versions from official PyPI with a generated hash lock and no reused bundled wheels. The first install timed out downloading tzdata; its log is retained. A longer-timeout retry is underway. The accepted environment and its historical pandas RECORD caveat remain preserved.

Clean replay and final artifact status will be appended after execution. No successful clean replay is assumed in advance.

## P12: manuscript and author review

The modular IEEEtran draft has been rewritten around checked results and explicit scope. Tables are generated from checked data, the general-mechanism figure remains unverified, all four requested author names/emails are present, and the bibliography differentiates accepted-manuscript metadata from published sources. Natural academic prose, negative findings and qualifications are retained. Pre-revision sources are archived.

Source-only checks passed for all reachable includes, balanced braces, citations, labels and numerical assertions. There was no TeX build, PDF render or page-count assertion. An Overleaf source ZIP and a versioned local research artifact are prepared after final replay checks. No materials are uploaded.

P12 cannot honestly be declared final submission approval: the venue/deadline, page-limit/anonymization fit, original proceedings identifier, Overleaf rendering and final human-author critique remain unverified. No technical supervisor sign-off is requested. The package is for the user's requested critique, not a guarantee of acceptance.

## Retained execution issues

- Initial clean install failed on a network timeout; preserved and retried independently.
- A metadata preflight used system Python without SciPy; rerun under the correct research environment passed. The actual experimental command always used the correct environment.
- The first exact-coverage test hit a floating probability-vector fixture issue; corrected fixture and retained failure, no scientific endpoint changes.
- The first paper-source backup command named a nonexistent tables directory and exited1. Its archive remains labeled as an incomplete attempt; the corrected source backup succeeded before edits.
- An evidence-status Git command accidentally ran in the non-repository parent and failed. The actual source-preservation check reran in the clone and found no tracked changes to accepted code, tests or archived results.

### Critique focus

The strongest claim is conditional: changing one retained contribution changes later honest-client rejection through the shared model in some fixed simulator states, with a positive primary mean over eligible new seeds. The study does not establish an exclusion cycle across populations. A reviewer should challenge trigger conditioning, the training-centroid focal-speaker rule, the narrow population, the lack of specificity against random omission, comparator hyperparameters and the distinction between accepted-source behavior and the separately labeled causal model. Additional broad deployment or fairness claims would require different experiments, rather than cosmetic wording.

Generated tables include all signs and seed SDs. The scientific trajectory plot was visually inspected as a standalone figure; this was not a manuscript build or PDF layout check. It shows descriptive means for the fixed154 eligible seeds with no timewise significance assertion. Source-only checks were repeated because this figure introduced a new asset dependency.

### Commands executed (principal entrypoints)

From the clone, using the original research environment for the prospective experiments:

```sh
/usr/bin/time -l .venv/bin/python -u experiments/pilot/sensitivity.py --config experiments/configs/fsdd_availability_confirmation_v1.json --out experiments/results/fsdd_availability_confirmation_v1
.venv/bin/python -m pytest experiments/verification/test_confirmation_stats.py -q
.venv/bin/python analysis/confirmation_stats.py --batch experiments/results/fsdd_availability_confirmation_v1 --out analysis/fsdd_availability_confirmation_v1
.venv/bin/python experiments/verification/audit_confirmation.py
.venv/bin/python -m analysis.policy_control_contrasts
.venv/bin/python -m pytest experiments/verification/test_gradient_comparators.py -q
/usr/bin/time -l .venv/bin/python -u experiments/pilot/gradient_comparators.py --config experiments/configs/gradient_comparators_v1.json --out experiments/results/gradient_comparators_v1
.venv/bin/python -m analysis.analyze_gradient_comparators
.venv/bin/python analysis/build_paper_tables.py
.venv/bin/python analysis/plot_confirmation.py
.venv/bin/python experiments/verification/check_paper_source.py ../research_docs/evidence/p09_p12_review_v1/paper_source_checks_release.json
```

Full stdout/stderr/resource logs are alongside results or in analysis. Source checks have distinct outputs because assets/formula source changed; unchanged scientific runs were not repeated. The exact clean install/acceptance commands are in `evidence/clean_replay_v1/` and the replay guide. `curl`, `pdfinfo` and `pdftotext -layout` acquired and checked the public ConTaFL paper. `git diff --exit-code` in the clone confirms accepted source/tests/results preservation. The local packaging command will verify every included payload hash and ZIP CRC.


### Final clean-environment outcome

The official-source retry succeeded. All 33 packages and 23,779 hashed RECORD entries verify with zero discrepancies. The canonical replay exactly matches final tensors, all 20 non-timing history rows, loaded data and partitions: accuracy .9200, macro-F1 .9183967673. The preselected positive speaker case exactly matches all recorded events/outcomes, fork tensors and final hashes. Clean tests: **16 passed in 2.56 seconds** (nine original tests, three statistical checks, four comparator checks). Integrity, canonical, natural and pytest exit codes are all zero. Acceptance criteria were not relaxed. See `evidence/clean_replay_v1/summary.json`, logs, JUnit XML and frozen hash lock. The original environment remains intact; its historical pandas qualification is not erased.

The local versioned research archive and Overleaf source package are under `submission_review_rc1/`, with SHA-256 and CRC/per-file verification. P11 is passed within this scope. P12 remains partial for the user's critique, Overleaf rendering, venue/page/anonymization requirements, original proceedings identifier and final human-author approval. No routine supervisor sign-off is requested; no manuscript compilation, upload or push occurred.


The first packaging attempt deliberately stopped at its exclusion guard because the recovered-source checkout contained a nested `.git` directory. No research archive was written and no files were uploaded. The valid but incomplete first-stage Overleaf ZIP and failure log remain under `evidence/p09_p12_review_v1/package_attempt1/`. The collector now excludes nested Git metadata as intended; the provenance Git bundle remains included. The corrected package is independently hash/CRC checked. Final manuscript-source changes only report the completed clean replay and retain existing scientific estimates.
