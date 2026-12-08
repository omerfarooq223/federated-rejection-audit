# Work Package 0 supervisor report

Date: 24 November 2026, Asia/Karachi.

## Outcome and scope

WP0 establishes a preserved operational baseline, an executed test suite, a canonical CPU reproduction and a source-grounded provisional manuscript. The honest-minority model-mediated exclusion mechanism remains **unverified**. No persistent trust, BRAE threshold modification, mitigation, logging instrumentation or causal intervention was implemented. Nothing was pushed, submitted or published. Stop here for supervisor review before WP1.

The preserved baseline is the user-linked repository at `98a86d7a392b0fe6a68f9818c2ae0a37c4a3b563`. The initial parent workspace was not a Git repository; the reference is a new child clone under `ASFL-IoT-Research/`. All new research artifacts are alongside it. Source and history are preserved in `research_docs/evidence/provenance/accepted.tar.gz` and `accepted.bundle`, with hashes and a clean-tree check. Original results are unchanged.

## Created deliverables

| Deliverable | Contents |
|---|---|
| `research_docs/SOURCE_STATE_MAP.md` | Provenance, repository coverage, state transitions with original source line ranges, directory map |
| `research_docs/BASELINE_REPRODUCTION.md` | Exact commands, effective configuration, raw outputs, archive comparison, test evidence, limitations |
| `research_docs/CODE_PAPER_DISCREPANCIES.md` | 18 material manuscript/code/entrypoint discrepancies and source locators |
| `research_docs/ENVIRONMENT.md` | OS, CPU/RAM/GPU/CUDA, Python, packages, installation provenance and failures |
| `research_docs/RESEARCH_LOG.md` | Session decisions, failures, executed evidence and scope boundaries |
| `research_docs/WP0_REPORT.md` | This supervisor-facing handoff |
| `AGENTS.md` | Persistent preservation, integrity, future experiment and manuscript instructions |
| `paper/main.tex`, `paper/sections/*.tex` | Modular IEEEtran manuscript: abstract, introduction, source boundaries, implementation-grounded system model, methodology, evaluation plan, limitations, provisional conclusion |
| `paper/references.bib` | Only inspected manuscript, repository and supplied dossier; no unverified recent-paper claims |
| `paper/figures/unverified_mechanism.tex` | TikZ hypothetical feedback figure, prominently labeled UNVERIFIED |
| `paper/tables/README.md`, `paper/README.md` | Reserved tables and build/scope instructions |
| `experiments/`, `analysis/`, `data/` | Non-destructive scaffolding; future pilot folders are empty, not implemented |
| `experiments/configs/wp0-environment-pins.txt` | Exact-version environment list |
| `research_docs/evidence/` | Source copies/extractions, snapshot and hashes, environment and package provenance, full execution logs, JUnit XML, baseline CSV/JSON/arrays/model outputs, build evidence |

## Commands actually executed

The full experiment/verification argv, timestamps, exit codes and log paths are in `evidence/commands.jsonl`. Initial installer attempts are in `evidence/environment/early-attempts.json`. The following is a readable command inventory; commands were executed, not merely proposed:

- Discovery: `pwd`, `ls -la`, `rg --files`, `git status --short`, `git rev-parse HEAD`; initial Git query returned 128 because parent was not a repository. `git clone https://github.com/omerfarooq223/ASFL-IoT-Research.git ASFL-IoT-Research` then succeeded. `git ls-tree -r HEAD`, `git archive`, `git bundle create --all`, `git bundle verify`, tracked-file SHA-256 checks.
- Resources: `uname -a`, `sw_vers`, `python3 --version`, `sysctl`, `system_profiler SPDisplaysDataType`, `command -v`, `uv python list --only-installed`, `uv --version`, `tectonic --version`, torch configuration and CUDA/MPS checks.
- Source reading: `rg`, `cat`, `sed`, `nl -ba`, Python notebook extraction, complete CSV parsing/arithmetic checks, layout-preserving `pdftotext`; `pdftoppm` representative source-page rendering and archived PNG contact-sheet review. A targeted filename search located the original manuscript. The sibling old checkout was not modified or substituted.
- Environment: `uv venv --python 3.11 .venv-wp0`; initial online install and explicit public-PyPI retry terminated during slow/repeated downloads. `uv venv --python 3.12 .venv-wp0-py312`; failed offline resolutions retained; compatible cached wheels plus pinned dependencies installed; seaborn fetched publicly; `uv pip freeze`, `uv pip check`, RECORD/hash verification. A fresh public pandas replacement was attempted after bundled binary differences were found; its slow download was terminated without installation. The tested bundled payload remains installed and archived.
- Tests: `.venv-wp0-py312/bin/python -m pytest -vv -ra --tb=long --junitxml=research_docs/evidence/tests/pytest.xml ASFL-IoT-Research/tests` with `PYTHONPATH=ASFL-IoT-Research`; macOS `sample` inspected slow first collection.
- Canonical CPU baseline: `/usr/bin/time -l .venv-wp0-py312/bin/python research_docs/evidence/baseline/run_brae_reference.py`, through the logged-command wrapper. The wrapper saves existing return values from accepted `run_federated`.
- Supplemental reference CLI: `.venv-wp0-py312/bin/python ASFL-IoT-Research/scripts/run_experiments.py --experiment trust --seeds 1 7 21 42 100 --rounds 20 --device cpu --out-dir research_docs/evidence/baseline/trust_cli`.
- Manuscript: `tectonic --keep-logs --keep-intermediates --outdir paper/build paper/main.tex`; a first overlapping initialization was terminated and retained as such; current-source build includes first-use dependency downloads. Final build verification is recorded below.

Artifact-authoring commands, including the saved external recorder and reproduction wrappers, write only new research files. Full command stdout/stderr are retained in files even when tool previews are shortened. No source or test modifications were made to obtain a pass.

## Tests and reproduced measurements

Initial unchanged suite: **9 passed**, exit 0, 134.99 s, no failure/skip/xfail or warning summary. Test collection dominated elapsed time; the native sample shows dynamic-library loading. These are nine limited existing tests, not validation of every manuscript claim.

Canonical 20-round CPU condition: digits, 10 clients, alpha .5, seed 42, 30% sign-flip, BRAE enabled with unchanged thresholds; static admission stays enabled; DATT/AsyncFLP/DP/PFL disabled. Final accuracy **.920000**, macro-F1 **.9183967673**, retained **7**, BRAE rejected **3**, online **10**, skipped flag **0**. Matching archive seed42 accuracy is identical; F1 differs by −1.11e−16. The archive exposes only the final row, so historical full trajectories and model hashes cannot be matched. This does not reproduce the five-seed aggregate or test causality.

CPU process resource report: 5.98 s elapsed, 364,216,320-byte maximum RSS, 315,622,432-byte peak footprint, zero swaps; internal training timer 1.534 s. Archive internal elapsed is 3.316 s on an incompletely specified GPU environment. No comparative runtime claim is justified.

Supplemental trust run: all five default seeds, 1,000 nodes, internally 50 rounds. At CV .5 DATT FNR **.005820±.000665**, FPR **.059290±.000930**; archive **.004400±.001746**, **.042750±.001930**. Static FNR is **.739640±.002988** versus archived **1.0**. This is a numeric archive mismatch, not concealed as a success. Notebook and CLI use different adversary distributions and time windows. Complete per-seed outputs and all CV comparisons are saved.

Eight archived suite summaries agree with raw CSV arithmetic across **708** numeric comparisons at tolerance abs 1e−12 / rel 1e−10. Internal arithmetic consistency does not prove original experimental provenance.

## Main audit implications

1. No persistent BRAE-to-DATT client-trust path exists; current code cannot support a trust-state starvation claim.
2. DATT Eqs (2)–(3) differ: fleet decline, raw IQR, inertia and clipping replace the manuscript's per-client drift/floor formulation.
3. Manuscript trust/quality/diversity aggregation coefficients are absent; weighting is staleness-only or uniform.
4. Local models use current global parameters; the simulator has no delayed upload queue. Staleness is contribution age.
5. BRAE and attacks use full models, including heads, rather than deltas. At ≤2 candidates BRAE is bypassed.
6. SADP has layer-name noise scales without an accountant, clipping, budget exhaustion or a demonstrated formal privacy guarantee.
7. PFL saves heads before filtering, exposes heads to server-side BRAE, lacks the stated regularizer and evaluates a post-training split of training data.
8. Standardization fits before train/test splitting. Notebook/CLI synthetic IoT generation and calibrated trust routines differ. Default "FedAvg" names still retain static admission unless explicitly disabled.

## Computational resources

Apple M2, 8 logical CPU cores, 8 GiB unified RAM; integrated 8-core Metal GPU. macOS 27.0.1 arm64. CUDA unavailable; MPS available but not used. Isolated Python 3.12.13; torch 2.15.0; NumPy 2.2.6; pandas 2.2.3; SciPy 1.18.1; scikit-learn 1.7.2; pytest 9.2.0. Exact full environment, build configuration and package provenance are retained. Torch used default 4 intra-op / 8 inter-op threads.

## Remaining scientific blockers

- Historical archive lockfile and full GPU hardware/software provenance are absent; one matching seed is not complete archive reproduction.
- Supervisor must select and explicitly document the canonical entrypoint before instrumentation, given notebook/package differences.
- Future honest-minority evaluation needs genuinely disjoint records and training-only preprocessing in a separately labeled variant.
- No client trace, paired experiment, rejection-causality result or novel mitigation exists. A complete cloneable state and policy-independent random schedules are future work.
- Recent comparator literature named by the dossier requires independent verification before novelty assessment.
- Large future grids require planning for this machine's 8 GiB RAM. WP0 execution itself fit in memory.

No unresolved scientific limitation is hidden by the successful baseline. WP1 must wait for supervisor review.

## Manuscript build and visual check

Tectonic 0.17.0 compiled IEEEtran, TikZ and the three-entry bibliography successfully (exit 0); first-use compilation took 788.79 s including format, package, font and map downloads. A network timeout fetching `kanjix.map` was retried successfully. `paper/build/main.pdf` is a two-page, letter-size PDF. Both pages were rendered with Poppler and visually inspected: readable equations and bibliography, no clipping or overlap, and a clearly labeled unverified mechanism figure. The final TeX log contains five underfull horizontal-box spacing warnings and font-shape fallback warnings during IEEEtran initialization; no overfull boxes, unresolved citations or fatal errors were found. Full compile output and rendered PNGs are retained under `evidence/latex/`. There is **no remaining LaTeX tooling blocker**.

## Final environment limitation and preservation check

The optional fresh pandas download was terminated after 471.61 s; no replacement installed. The final isolated environment is the same tested environment, with compatible dependencies confirmed by `uv pip check`. Its pandas payload comes from the bundled runtime and has 44 binary differences against embedded RECORD hashes; the exact installed payload is preserved as a SHA-256 identified local wheel. Torch's 13,061 checked hashes and pytz's 616 checked hashes match their RECORD entries. This is an explicit package-provenance/portability limitation. Corroboration in an independently provisioned environment remains advisable before publication; it is not a hidden algorithm change. All failed and terminated installer attempts remain in the evidence logs.

The final source hash comparison found **zero changed tracked files** and an empty `git status --porcelain`; HEAD remains the original SHA. The final manifest is `evidence/environment/manifest-final.json`. The Git bundle verifies as complete history. No pending background experiment or publication operation is left running at handoff.

## Same-environment repeatability

A second canonical CPU run was saved separately as `evidence/baseline/brae_seed42_repeat/`. Its final model tensors are bitwise identical to the first run (maximum absolute difference 0.0); all non-timing fields across the 20-row history are identical. `repeat_verification.json` and command logs provide the comparison. This is same-environment repeatability, not independent hardware or fresh-package validation.
