# WP0 source and state map

Date: 2026-11-24 (Asia/Karachi). Reference commit: `98a86d7a392b0fe6a68f9818c2ae0a37c4a3b563`.

## Provenance

The starting workspace contained only `Blockchain Final Idea.pdf` and was not a Git repository. The user-specified GitHub repository was cloned into `ASFL-IoT-Research/`; its initial tracked tree was clean. The accepted code is preserved without edits in that clone, `evidence/provenance/accepted.tar.gz`, and a full-history `accepted.bundle`. `tracked-sha256.json` records all tracked file hashes. This is the retrieved repository reference, not proof that this exact commit generated every archived value. No original source ZIP was supplied in this workspace.

The original manuscript was located at `/Users/muhammadomerfarooq/Desktop/omer/Research Papers/ASFL-IoT Paper.pdf` and copied byte-for-byte to `evidence/source/ASFL-IoT-Paper.pdf`. The dossier is the original workspace PDF; extracted text of both is retained under `evidence/source/`. The manuscript has six pages and dossier sixteen. Page 3 of the manuscript and page 2 of the dossier were rendered and visually checked. All pages were read via layout-preserving extraction. Related-paper statements in the dossier are attributed proposal content, not independently verified literature findings.

An existing sibling checkout `../ASTL-IoT Research/` was discovered while locating the manuscript. It was not selected as the baseline or modified; the explicit GitHub URL determines this audit's reference. Its unrelated archived ZIP is not substituted for the requested repository.

## Repository coverage

All tracked paths are inventoried in `evidence/provenance/git-tree.txt` and hashed. Inspected: every package module; all tests; both scripts; every notebook cell (26 cells, including an empty final code cell); README, packaging, license, citation/acceptance metadata; hidden GitHub CI, issue and pull-request templates; every archived CSV and config. Notebook text is retained in `evidence/source/notebook_cells.txt`. CSV schema/row-count, numeric summary and raw integrity checks are recorded separately. Existing PNG/SVG figures are archival visualization artifacts, not raw causal evidence; their hashes are preserved and their rendered content is checked against the archived summary values. No hidden untracked implementation was present in the new clone.

## State transitions (paths relative to ASFL-IoT-Research/)

| State | Initialization and transition | Source |
|---|---|---|
| Python, NumPy legacy and torch RNG | Seeded once per run; CUDA flags only if CUDA available. Later draws shared across training, sampling and evaluation; not independent exogenous streams. | `asfl_iot/federated.py:31–39,102,123–159`; `dataset.py:74–99` uses an independent seeded Generator for partitions |
| Data and client partitions | Load once; standardize all records before train/test split; Dirichlet partitions of training labels, min size retry then uniform fallback after 200 attempts. | `dataset.py:12–99`; `federated.py:109–111` |
| `global_model`, `global_params` | Initialize MLP; successful round replaces full model or shared body average; then Gaussian noise if selected; skipped rounds leave parameters unchanged. | `federated.py:113–114,253–270`; `models.py:8–105` |
| `client_heads[cid]` | Initially None. Online trained client saves head before attack injection and before BRAE, including a client later rejected. Later local models combine latest global body with saved head. | `federated.py:115,190–220` |
| `prev_theta`, `prev_mu` | Scalars initialized to 0.55. Updated only by DATT; fleet statistics, not per-client reputation. | `federated.py:117–118,142–152`; `datt.py:11–98` |
| Trust/anomaly arrays | Fresh Normal/Beta draws each round; known simulated adversary identities receive a different sampling distribution. Clipped to [0,1]. No dependence on previous BRAE geometry or decisions. | `federated.py:128–139` |
| `byz_clients` | Fixed sampled IDs per run; integer truncation of N×fraction; package skips NumPy choice when zero, notebook does not. | `federated.py:123–124`; notebook cell 9 |
| Admitted / online | DATT, default static threshold, or permissive admission; packet-loss draws occur only for admitted clients. Sync quorum uses total fleet denominator. | `federated.py:141–179` |
| Local model and optimizer | New model per participating client, loaded from current global state; SGD momentum 0.9 recreated per local call, no cross-round optimizer state. | `federated.py:42–67,185–210` |
| Submitted models | Full CPU-cloned parameter dicts; attacks transform full parameters (-3×, +5 Gaussian, 10×). | `models.py:33–35`; `federated.py:212–223`; `brae.py:65–88` |
| BRAE temporary state | Coordinate median (torch lower middle for even cohorts); Euclidean distance; median/MAD of scalar distances +1e-12; cutoff med+3MAD; cosine(full model,global) ≥−0.3. At ≤2 models bypass. Returns original-candidate list indices and aggregate detected count, distances/cosines for >2. | `brae.py:21–62`; `federated.py:230–241` |
| Aggregation weights | exp(−0.3×staleness) normalized over retained IDs; underflow fallback uniform; otherwise uniform. No trust, quality/diversity or sample-count coefficient. | `asyncflp.py:12–42`; `federated.py:243–260`; `models.py:67–105` |
| `staleness` | Starts zero; increments all each completed or skipped iteration in package; resets retained contributors only. Rejected clients accrue staleness. It is rounds since contribution, not the age of a submitted model: local training uses fresh global parameters. | `federated.py:119,165,178,227,240,272–275` |
| Noise | Applied after filtering/averaging to every parameter including global head. SADP scale head .6×base, other weights .8×base, other biases .35×base; no accountant. | `sadp.py:11–59`; `federated.py:262–268` |
| History | Global test accuracy, macro-F1, counts, configuration labels, cumulative elapsed time. Quorum skips recorded; other empty-round paths continue without a row. `detected` is all BRAE rejections, not verified malicious detections. | `federated.py:162–179,225–241,277–295` |
| Return state | Global parameters, heads, partitions and data only. No RNG, staleness, adversary IDs, fleet threshold, round counter or optimizer state: not a restart checkpoint. | `federated.py:299–306` |

## Personalization and evaluation

`pfl.py:17–93` uses `state['data']` training records and partitions, then takes a new 35% split for evaluation **after training on those records**. Tiny and single-label clients are excluded. Model recreation defaults to hidden=96 and will not load arbitrary wider state. Local heads may never have been updated for inactive clients; those clients fall back to the global head. The global head is not trained by body-only aggregation, but is still perturbed by DP. Thus global PFL test scores are not personalized-head test scores. No persistent per-client trust, certificate state, delayed-upload queue or mitigation is found.

## New directory layout

`research_docs/` reports and evidence; `ASFL-IoT-Research/` untouched reference; `.venv-wp0/` isolated runtime; `experiments/source_snapshot/` archive pointer; `experiments/pilot/{src,configs,traces,tests,reports,results/{raw,summary}}` empty future-work scaffolding; `experiments/{configs,raw,processed}`, `analysis/`, `data/`; `paper/{sections,figures,tables,build}` provisional manuscript. Empty folders do not imply implemented experiments. WP1 and later work have not begun.
