# WP0 computational environment

Inspection date: 24 November 2026, Asia/Karachi. Machine manifest and raw inspection output: `evidence/environment/manifest.json`, `collect.log`, `torch-config.txt`.

| Resource | Observed |
|---|---|
| OS | macOS 27.0.1, build 26A434; Darwin 27.0.0; arm64 |
| CPU | Apple M2, 8 logical CPUs |
| Physical RAM | 8,589,934,592 bytes = 8 GiB unified memory |
| GPU | Integrated Apple M2, 8 GPU cores; Metal 4 |
| NVIDIA / CUDA | No nvidia-smi; torch.cuda.is_available() false; torch.version.cuda null; USE_CUDA=OFF |
| Apple acceleration | torch.backends.mps.is_available() and is_built() true; **not used** in CPU reproduction |
| Default shell Python | Homebrew CPython 3.14.3 |
| Active isolated research Python | CPython 3.12.13, `.venv-wp0-py312/` |
| Thread configuration | Default torch intra-op 4, inter-op 8; not overridden |
| Tools | uv 0.10.9; Tectonic 0.17.0; Poppler pdftotext/pdftoppm available; pdflatex/latexmk/standalone bibtex absent |

## Dependency strategy and provenance

The upstream requirements specify lower bounds, not an exact environment. Historical archive versions are unavailable. The installed environment is a new compatible macOS CPU environment, not a reconstruction of the original notebook GPU environment.

An initial isolated Python 3.11.15 environment `.venv-wp0/` was created. Online installs retried/advanced too slowly and were terminated, not reported as successful; retained logs are `install.log`, `install-pypi.log` and `early-attempts.json`. A separate Python 3.12.13 environment was then created to use locally cached compatible packages. Offline resolution initially failed because not every latest dependency wheel was cached; every failed resolution has a separate command log.

The complete cached torch 2.15.0 cp312 arm64 package was repackaged into a local wheel without changing its payload. Its 13,061 hashed RECORD entries match. pandas 2.2.3 and pytz 2026.6 were initially repackaged from the Codex bundled Python runtime. Pytz's 616 hashed entries match; pandas has 44 binary RECORD mismatches. The pandas wheel is retained as the exact environment payload, **not claimed to be an unmodified upstream wheel**. A fresh public pandas 2.2.3 replacement was attempted but terminated after roughly eight minutes of slow download; it did not install. The installed bundled payload remains the environment for both tests and the canonical baseline. `wheel-integrity.json` preserves these findings; the abandoned replacement and final installed environment are recorded in the replacement log and `manifest-final.json`. Package integrity here is consistency with local RECORD metadata, not independent signature verification.

Seaborn 0.13.2 was fetched from public PyPI. Cached dependencies were pinned where necessary (notably filelock 4.2.7). The resulting versions meet upstream lower bounds. `pip-check.log` records dependency compatibility; `requirements-freeze.txt` records exact versions/direct wheel paths. Reinstall from this workspace using:

```sh
uv venv --python 3.12 .venv-wp0-replay
uv pip install --python .venv-wp0-replay/bin/python -r research_docs/evidence/environment/requirements-freeze.txt
```

Torch is referenced by a retained local wheel; freeze file paths are specific to this workspace. Use the retained wheel hashes to relocate the archive rather than assuming path portability. A portable exact-version list is also retained. No system Python packages or accepted source dependencies were edited.

## Execution and measurement limits

The CPU baseline explicitly passes `device='cpu'`. No GPU speed or CUDA reproducibility claims are made. CPU memory and elapsed resource measurements are captured with `/usr/bin/time -l` for the federated baseline. The dossier suggests 16 GiB for later pilots, but this machine has 8 GiB: WP0 is small enough to attempt, while large later grids need resource budgeting. Historical GPU times are not directly comparable to this CPU execution.

Tectonic is capable of IEEEtran/TikZ/BibTeX builds but required substantial first-use downloads. The first overlapping initialization attempt was stopped; its log and exit code are retained. Final build status is documented in WP0_REPORT and `evidence/latex/`.

## Final environment disposition

The optional registry pandas download was stopped without replacing the installed package. The dependency check still passes. The final environment uses the same archived bundled pandas payload as the successful tests and canonical CPU run. All 44 binary hash differences against its embedded RECORD remain disclosed, with the exact installed payload preserved as a hashed wheel. This limits upstream-binary provenance and portability; it is not an unreported code change or a numeric reproduction failure. `manifest-final.json` records the final state. A future independently provisioned environment should corroborate this run before publication.

## P09–P12 measured CPU use

The fixed160-seed FSDD confirmation run used1195.57seconds wall and352960512bytes peak RSS (336.61MiB), with zero process swaps. The common-gradient50-run benchmark used11.72seconds and333217792bytes (317.78MiB). These were laptop CPU runs, not isolated performance benchmarks. No CUDA/GPU/Kaggle was needed. The original Apple M2/8-core/8GiB machine and research environment remain preserved. A separate official-PyPI hash-locked replay environment is being checked under `evidence/clean_replay_v1/`; its first install timeout is retained.


### Final clean-environment outcome

The official-source retry succeeded. All 33 packages and 23,779 hashed RECORD entries verify with zero discrepancies. The canonical replay exactly matches final tensors, all 20 non-timing history rows, loaded data and partitions: accuracy .9200, macro-F1 .9183967673. The preselected positive speaker case exactly matches all recorded events/outcomes, fork tensors and final hashes. Clean tests: **16 passed in 2.56 seconds** (nine original tests, three statistical checks, four comparator checks). Integrity, canonical, natural and pytest exit codes are all zero. Acceptance criteria were not relaxed. See `evidence/clean_replay_v1/summary.json`, logs, JUnit XML and frozen hash lock. The original environment remains intact; its historical pandas qualification is not erased.

The local versioned research archive and Overleaf source package are under `submission_review_rc1/`, with SHA-256 and CRC/per-file verification. P11 is passed within this scope. P12 remains partial for the user's critique, Overleaf rendering, venue/page/anonymization requirements, original proceedings identifier and final human-author approval. No routine supervisor sign-off is requested; no manuscript compilation, upload or push occurred.


## Strengthening completion,25 November2026

All1024 fixed confirmation cases completed:512 shared fresh seed families across FSDD and WISDM. FSDD mean .12484375, conservative joint interval[-.01134968,.26103718]; WISDM mean .0140625, interval[-.09857816,.12670316]. Both prespecified decisions fail; no seed/sample expansion or favorable primary-analysis substitution. Both full512-case audits pass, with exact first-seed replay and age-only model invariance. Earlier results remain unchanged.

FSDD training:2051.81s,372080640bytes peak RSS; WISDM:1426.22s,371294208bytes, concurrently on the M2 CPU. No GPU needed. Donor enumeration765branches and filter-input factorial1232combinations complete with exact reconstructed branch hashes. WISDM preprocessing/eligibility failure and source-check corrections are retained. Seven new unique formula/control tests pass; source-only manuscript checks include the newly requested dataset citation. No manuscript compilation or upload. See STRENGTHENING_REPORT.md for evidence, commands, interpretation and remaining publication limits.
