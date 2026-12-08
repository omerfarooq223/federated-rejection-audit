# P04–P08 execution and scope review

Date: 25 November 2026 (Asia/Karachi). Accepted SHA: `98a86d7a392b0fe6a68f9818c2ae0a37c4a3b563`.

| Checkpoint | Work completed in this phase | Decision |
|---|---|---|
| P04 | Reused the completed exhaustive260-case/157060-event audit; no unchanged test rerun | PASS remains valid |
| P05 | Audited all138 control/speaker cases, assignments, matched counts, weights, ages, trigger eligibility, shams, outcomes and final hashes | PASS within tested policies |
| P06 | Verified source archive CRC/commit/hash and all3000 audio file hashes; rebuilt feature arrays exactly; rechecked split, natural speaker mapping, equal local budgets and all108 speaker cases | PASS for this six-speaker, known-speaker benchmark |
| P07 | Acquired/inspected four closest full methods, verified recent metadata, built the claim/evidence/prior-work matrix and examined every positive inclusion case | PARTIAL: bounded candidate contribution defined, novelty not established; ConTaFL full methods and compatible numerical comparisons remain |
| P08 | Selected the tracker’s bounded-audit route and aligned working title, introduction, definitions, related work, limitations and conclusion | PASS for claim alignment, not broader deployment validity |

## What was verified

`ASFL-IoT-Research/analysis/p05_p06_reaudit_v1/summary.json` records **138 cases:137 triggered and one no-trigger**, with **137214 branch records and8706 warm-up records**. Each case's source/config, data, partitions, source-defined split, initialization and schedule provenance was checked. Every earlier eligible trigger was ruled out from the saved warm-up trace; the no-trigger condition was not forced or replaced. All seven intervention assignments, conditional random omission and equal-count arms were checked against the frozen seeded rule. All rejection/weight/staleness transitions, outcome links and exact shams passed.

The FSDD source contains3000 distinct file hashes with no byte-identical files shared across train/test. Rebuilt feature arrays match the preserved cache bit for bit. This does not establish acoustic independence, eliminate near-duplicates/session correlations or make the test speaker-disjoint. Client IDs are the explicit six speakers; 2700 training and300 test utterances retain the official split. Ten training utterances per digit per speaker are sampled; no native label skew is fabricated. Minority utility is the selected speaker's50 held-out utterances, not the digit pilot's label-subset metric.

Three prespecified diagnostic replays match every saved warm-up/outcome/event row: seed107/uniform/trigger-start10 from natural v1; seed1833088583/uniform from the precision audit; and its seed366273169/uniform no-trigger condition. They validate existing outputs and do not add independent research replications.

## Positive-case pathway inspection

All seven positive inclusion cases across the speaker studies were inspected at their saved pre-aggregation states. Each intervention changes the immediate model. Four uniform-weight cases (three distinct seeds) also show unchanged next models after altering only contribution ages. The known simulator uses fixed schedules and client-round random streams, with no PFL head memory, privacy noise or admission filtering in these speaker cases. These checks support the model pathway in those states; matched swaps preserve participation count. The three staleness-weighted positive cases retain both model and age pathways and are not labeled model-only evidence.

The quantitative immediate model changes and case identities are in `positive_inclusion_forensics.csv`. This is retrospective mechanism inspection of all observed positives, not a new prospective effect estimate or confirmation on new people. P09's failed precision criterion is unchanged.

## P07 source and contribution review

The fair-detection journal XML was reviewed at its methods/evaluation sections. Newly archived primary PDFs support method/setup inspection of History2021, Bucketing2022 and DeMoA2026. Source URLs, PDF metadata and SHA hashes are in `research_docs/evidence/literature/p07_source_manifest.json`. The matrix records overlap and each source's inspection level, without claiming an exhaustive proof review or numerical reproduction.

ConTaFL's title/authors/DOI and institution abstract were verified through its institutional record and Crossref. Its publisher stamp request returned418, the direct publisher PDF also failed, and the institutional author PDF returned403. Those logs are retained. No algorithm detail beyond the verified abstract is used to claim priority or superiority. P07 remains partial; obtaining a legitimate full copy would remove that access gap, but would not itself complete comparator experiments or establish novelty.

`CLAIM_EVIDENCE_MATRIX.md` is the detailed claim register. Candidate contribution: an implementation-specific paired-state characterization with replayable positive, zero, transient and no-trigger evidence. Generic honest-minority exclusion, temporal robust-learning failures and tail-aware rehabilitation already have prior work. No new mitigation, first-ever priority or state-of-the-art claim is made.

## P08 binding scope decision

Working title: **Auditing Model-Mediated Rejection of Honest Minority Clients in ASFL-IoT**.

The paper concerns the recorded implementation and a separately labeled controlled round simulator, constructed digit clients and known-speaker FSDD utterances. Minority denotes statistical label/support or training-feature atypicality, not a demographic inference. ASFL-IoT identifies the framework being audited. Its name is not evidence of delayed model uploads, physical IoT deployment, formal privacy or unseen-person generalization.

The source still freshly initializes local models and tracks rounds since retained contribution; no message-arrival queue was introduced. The wider asynchronous-IoT-mechanism route is not claimed. A third bounded HAR acquisition attempt timed out after180seconds, retaining651185bytes of an invalid partial ZIP; no data from it entered experiments. Narrowing follows the explicit alternative in P08, not a claim that this download or deployment test succeeded.

The provisional title was changed in `paper/main.tex`; historical manuscript/proposal citations keep their original titles. The manuscript now explicitly states scope and reports the new forensics. No local compile or PDF rendering was performed; the old PDF is not the current source.

## Commands, new sources and preservation

Executed from the repository root:

```sh
.venv/bin/python experiments/verification/audit_controls_natural.py --out analysis/p05_p06_reaudit_v1
```

The command rebuilt features from the validated source using the existing extractor, audited all four batches, ran three exact replays and inspected seven positive forks. Its stdout/stderr is retained as `research_docs/evidence/p00_p04_reaudit_v2/P05_P06_audit.log`. Primary source downloads used public PMLR/OpenReview/author-repository URLs with bounded curl calls; every completed PDF was validated using pdfinfo and extracted with pdftotext. Web-tool connection failures, blocked ConTaFL requests and incomplete HAR acquisition are not represented as successful full-text/data retrieval.

New maintained audit source: `experiments/verification/audit_controls_natural.py`. New evidence: `analysis/p05_p06_reaudit_v1/`, validated source PDFs/text/hash manifest, retained failed-download logs and HAR attempt3 status. New claim documentation: `CLAIM_EVIDENCE_MATRIX.md`; tracker and manuscript sources updated. Existing scientific grids remain438 configurations/runs; validation replays are not added to that number.

Accepted source/tests/archives remain unchanged, with no thresholds, persistent trust or mitigation added. No GPU, push or manuscript build was used. P07, P09, P10, P11 and P12 remain open/partial. Current tracker count: **eight scoped passes, five open/partial**.
