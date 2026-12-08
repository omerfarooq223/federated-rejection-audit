# WP0 baseline and exploratory pilot setup

The sections below retain the original environment and experiment record. For the ICIT 2027 conference scope, see the publication tracker in the research workspace.

Branch: `codex/model-mediated-exclusion`. Original baseline: `98a86d7a392b0fe6a68f9818c2ae0a37c4a3b563`; `main` still points to it. The original source archive and full-history Git bundle remain in `../../research_docs/evidence/provenance/`. Original implementation and `results/` are unchanged. New work is uncommitted locally; nothing has been pushed.

## Run and evidence

The existing isolated Python 3.12.13 environment is accessible as `.venv/` from the repository root. Exact versions are in `configs/environment.txt`. The existing single pytest execution passed **9 tests in 134.99 s**, with no failures. Its complete log and JUnit XML remain at `../../research_docs/evidence/tests/`; tests were not repeated merely to reorganize files.

Run the representative CPU condition from the repository root, choosing a **new** output directory each time:

```sh
.venv/bin/python experiments/run_baseline.py \
  --config experiments/configs/baseline_cpu.json \
  --out experiments/results/new_run
```

`results/baseline_cpu_seed42/` contains the current branch's 20-round history, effective configuration, environment/run manifest and archive comparison; adjacent `.log` retains stdout/stderr. Final accuracy **0.9200**, macro-F1 **0.918396767**, 7 retained clients and 3 BRAE rejections. Accuracy matches the archived seed-42 row; macro-F1 differs by -1.1e-16. This is one seed, not the paper's five-seed mean or evidence of the proposed exclusion mechanism.

This is digits, 10 clients, seed 42, alpha .5, 30% full-parameter sign-flip, BRAE enabled, default static trust admission enabled, and DATT/AsyncFLP/DP/PFL disabled. The runner calls the accepted implementation without hooks or policy changes. It refuses to overwrite an existing output directory. This condition exercises BRAE; DATT and staleness findings below are source-audit findings, not results of this condition.

## Verified implementation boundaries

- `asfl_iot/brae.py:36–62`: full-model MAD-distance and cosine tests, including heads, against the global full model; no delta conversion. Cutoffs remain beta=3, cosine=-.3. At two or fewer candidates filtering is bypassed. `detected` counts every rejection, not confirmed malicious clients.
- `asfl_iot/federated.py:128–139,230–241`: trust/anomaly telemetry is newly sampled each round and conditioned on simulated adversary identity. BRAE decisions do not update client trust. `datt.py:37–53` uses fleet-mean decline, raw-trust IQR, inertia and clipping; manuscript Eqs. (2)–(3) instead specify per-client positive drift and a threshold floor.
- `asfl_iot/federated.py:190–200,272–275`: clients train from the latest global parameters. Staleness increments for all clients and resets only for retained contributors; rejected clients accrue staleness. This measures contribution age, not delayed-upload age. `asyncflp.py:12–42` uses staleness-only weights, without manuscript Eq. (4)'s quality/diversity coefficient.
- Heads persist before BRAE filtering; the personalized evaluator splits already-trained records, and standardization precedes train/test splitting. SADP supplies parameter noise without a demonstrated end-to-end privacy accountant. These limitations are preserved, not silently repaired.
- Notebook and CLI trust experiments use different anomaly distributions and averaging windows; synthetic IoT generators also differ. The complete existing discrepancy audit is `../../research_docs/CODE_PAPER_DISCREPANCIES.md`.

## Resources and remaining limits

Apple M2, 8 CPU cores, 8 GiB RAM; CUDA unavailable, integrated MPS GPU available but unused. Python 3.12.13, torch 2.15.0, NumPy 2.2.6, pandas 2.2.3. `uv pip check` passes. The environment reuses bundled pandas binaries with 44 differences against embedded RECORD hashes; the exact wheel and full manifest are retained in `../../research_docs/evidence/environment/`. The attempted public-wheel replacement did not install. Independent clean-environment corroboration and historical GPU/package provenance remain unresolved.

`../analysis/` is reserved for analysis of new runs. `../paper/` contains the source-supported IEEEtran draft; compile with `tectonic --outdir paper/build paper/main.tex` from the repository root. Contributions, causal results and novelty remain pending. No persistent trust or mitigation is implemented. Later authorized causal instrumentation and follow-up experiments are documented in `../analysis/PILOT_REPORT.md`; they are separate from the accepted baseline.

## Subsequent authorized pilot

The user authorized experiments beyond the initial baseline setup. The complete current evidence and limitations are in [`../analysis/PILOT_REPORT.md`](../analysis/PILOT_REPORT.md). Passive instrumentation preserves the baseline model bit for bit. Separate exploratory causal grids execute 120 configurations, not 120 independent seeds; all reuse five seeds. No sustained ten-round rejection amplification is established. Research code is under `pilot/`, configs under `configs/pilot_v*.json`, and all raw outputs under `results/pilot_v*/`.

The Kaggle notebook and private-upload source ZIP are under `kaggle/`; they prepare independent replication and have not been executed remotely. CPU is sufficient for the current pilot. No persistent trust or mitigation is added. Earlier setup-only scope descriptions above are historical.
