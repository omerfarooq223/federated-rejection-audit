# Local research artifact replay

This is a review artifact, not a public release or a submission. The accepted source commit is `98a86d7a392b0fe6a68f9818c2ae0a37c4a3b563`; the research snapshot is identified by the archive's SHA-256 and per-file manifest, not by that original Git SHA. No research commit or push is implied. Preserve the included MIT notice for original code. Human authors decide licensing of new research code before a public release.

Unpack into a new directory. Keep `ASFL-IoT-Research/` alongside `research_docs/`. Do not write into any included result directory. Install Python3.12 and uv, then, from the unpacked workspace root:

```sh
uv venv --python 3.12 .venv-research-clean-py312
uv pip install --python .venv-research-clean-py312/bin/python --require-hashes --index-url https://pypi.org/simple -r research_docs/evidence/clean_replay_v1/requirements.lock
cd ASFL-IoT-Research
../.venv-research-clean-py312/bin/python -m pytest tests -q
../.venv-research-clean-py312/bin/python experiments/pilot/sensitivity.py --config experiments/configs/fsdd_availability_confirmation_v1.json --out experiments/results/fsdd_confirmation_new_replay
../.venv-research-clean-py312/bin/python analysis/confirmation_stats.py --batch experiments/results/fsdd_confirmation_new_replay --out analysis/fsdd_confirmation_new_replay
../.venv-research-clean-py312/bin/python experiments/pilot/gradient_comparators.py --config experiments/configs/gradient_comparators_v1.json --out experiments/results/gradient_comparators_new_replay
```

The confirmation run measured about20minutes on an M2 CPU, under0.4GiB process RSS. That is a measured local budget, not a runtime guarantee. Use new output names on every attempt; entrypoints reject existing run directories. The original research environment is intentionally absent from the archive. Historical absolute interpreter paths are provenance, not portable execution commands.

Clean acceptance evidence is under `research_docs/evidence/clean_replay_v1/`. `acceptance.json` predates clean outcomes. `experiments/verification/replay_reference.py` accepts explicit source, config, reference and new output paths for canonical replay. `clean_natural_replay.py` is the fixed recorded workspace acceptance command; for repeated execution, copy it with a new destination instead of overwriting its preserved evidence.

FSDD is included at source commit `26eb9aaf76e81b692f806f9140c2d2777410d7a1`. Credit Jakobovski and FSDD contributors: https://github.com/Jakobovski/free-spoken-digit-dataset . Source and the derived log-mel feature cache are under CC BY-SA4.0: https://creativecommons.org/licenses/by-sa/4.0/ . Transformations are described in `experiments/pilot/natural.py` and the feature manifest; this research is not endorsed by dataset contributors. Keep source attribution and share-alike conditions with redistributed dataset material. The upstream source ZIP retains its notices. Publisher full-text PDFs, environments, caches, incomplete downloads and stale manuscript builds are excluded.

`SHA256SUMS.json` inside the research archive covers each included file. Verify it before replay. The sibling `.sha256` records the archive's own checksum. The Overleaf archive includes only reachable manuscript source, bibliography, the hypothesis figure and generated tables; it contains no compiled PDF. Page count, rendering, anonymization and venue fit remain for author review.

## RC2 strengthening replay

RC1 remains preserved. RC2 adds WISDM data, balanced omission pilots, exhaustive donor/filter-input diagnostics and the fixed512-seed-per-dataset confirmation. Neither new primary decision passed. This is not a new public release or submission approval. Dataset/source notices remain distinct from code licensing; the WISDM source README and its requested2010 citation are included. No broad open-license claim is made for that dataset.

From the unpacked clone, with the verified parent clean environment:

```sh
../.venv-research-clean-py312/bin/python experiments/pilot/omission.py --mode balanced --config experiments/configs/fsdd_balanced_confirmation_v1.json --out experiments/results/fsdd_confirmation_new_replay
../.venv-research-clean-py312/bin/python experiments/pilot/omission.py --mode balanced --config experiments/configs/wisdm_balanced_confirmation_v1.json --out experiments/results/wisdm_confirmation_new_replay
../.venv-research-clean-py312/bin/python -m analysis.bernstein_confirmation --fsdd-batch experiments/results/fsdd_confirmation_new_replay --wisdm-batch experiments/results/wisdm_confirmation_new_replay --out analysis/confirmation_new_replay
../.venv-research-clean-py312/bin/python experiments/verification/audit_omission.py --batch experiments/results/fsdd_confirmation_new_replay --out analysis/fsdd_new_replay_audit
../.venv-research-clean-py312/bin/python experiments/verification/audit_omission.py --batch experiments/results/wisdm_confirmation_new_replay --out analysis/wisdm_new_replay_audit
```

Do not reuse any existing output name. The two training runs measured34.2 and23.8minutes respectively and can run concurrently if resources permit, with combined peak process RSS around0.7GiB. The verified environment/platform is Python3.12 on macOS arm64; other platforms need their own compatible installation and stated numerical checks. The archive excludes environments and downloaded publisher full texts.

Current interpretations, failed criteria, protocol amendment, unused inherited metadata and source-check corrections are documented in `STRENGTHENING_REPORT.md`. The active learning fields, frozen inference block and explicit balanced entrypoint govern the trial, rather than copied historical secondary metadata. Per-file hashes and ZIP CRCs are checked during packaging; the corrected source-only manuscript check is `evidence/strengthening_v1/paper_source_checks_rc2_final.json`. No TeX engine is invoked.

## RC3 reviewer revision

RC3 preserves every RC2 scientific run/configuration and adds only a post-review descriptive exposure audit and source revisions. `main.tex` is the paper; `supplement.tex` separately contains the full contextual gradient benchmark and its failed attack cases. All main scientific results and failed decisions are unchanged. The reviewer comments and response are `CONFERENCE_REVIEW_RC2.md` and `REVIEW_RESPONSE_RC3.md`; this was a simulated internal review by the authoring assistant, not an independent external review.

Use `submission_review_rc3/overleaf_rc3.zip` for the updated sources. The local research snapshot identifier is `review-rc3-2026-11-26`. RC1/RC2 archives remain unchanged. Source checks cover both documents, but neither was compiled locally. The historical RC2 authoring script should not overwrite manually reviewed RC3 sources. Reproduce the registered experiments using the unchanged commands above; the added descriptive audit uses `python -m analysis.reviewer_descriptives` in the clean environment and requires a new output directory on rerun. Scientific/venue adequacy and Overleaf layout remain open.
