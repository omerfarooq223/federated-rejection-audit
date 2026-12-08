# Research instructions

## Project and evidence

- Target VFAST Transactions on Software Engineering. Use Q3-level empirical rigor as the design standard.
- Follow [the journal experiment plan](research_docs/VFAST_JOURNAL_EXPERIMENT_PLAN.md) and update [the checkpoint tracker](research_docs/PUBLICATION_PLAN.md) after completing a stage. Historical decisions and run evidence are under `research_docs/`. Mentor and peer comments are informal feedback.
- The workspace repository is `omerfarooq223/blockchain-paper`. The nested `ASFL-IoT-Research/` checkout is the separate ASFL-IoT reference clone. Preserve the accepted implementation and archived results at `98a86d7a392b0fe6a68f9818c2ae0a37c4a3b563`. Keep the journal work on a separate research branch. Push, publish, or upload only with explicit authorization.
- Use a fresh output directory for each run. Save the command, exit status, stdout/stderr, seed list, configuration, environment, and data/split hashes. Retain failures and prior decisions. Keep LaTeX files gitignored.
- When space is tight, check old `experiments.zip` files and other generated archives for redundancy. Retire obsolete copies after verifying recovery of every payload by SHA-256. Keep unique payloads, checksums, and restore instructions, plus the raw results and run logs.

## Experiments

- Use independent participants and matched-budget replays. Freeze eligibility, cohort assignments, endpoints, practical effect sizes, seeds, tie rules, and the analysis before opening evaluation outcomes. Split records before preprocessing, fit transforms on training only, and isolate evaluation data from model selection and scoring inputs.
- Verify fixed-seed model and metric invariance for logging changes. Clone fork state and reuse exogenous events and minibatches across arms. Preserve baseline BRAE geometry and thresholds. Keep deployment claims within the evidence. Persistent trust feedback and mitigation are outside the current study.
- Distinguish full-trace matches, rejection summaries, and matched omission costs. Forced inclusion is an audit intervention. Repeated rejection alone cannot establish model-mediated exclusion or amplification. Report null results and uncertainty at the appropriate clustered or paired unit.
- Run the development feasibility pilot on local CPU first. Record wall time, peak memory, disk use, and projected batch cost before choosing the platform for confirmation. Prefer identical code and pinned inputs across platforms.

## Writing and Overleaf

- Deliver exactly two journal source files for Overleaf: `main.tex` for the entire manuscript and `references.bib` for its BibTeX entries. Store them together in a separate journal source directory. Put `\bibliography{references}` in `main.tex`. Embed tables and any LaTeX-generated figures so the handoff needs no other project files beyond the venue template.
- Preserve the historical ICIT source at `ASFL-IoT-Research/paper/icit2027_standalone.tex`. Use the current venue template for the journal. The user compiles in Overleaf. Run a local build only on request.
- Write natural academic English. Check manuscript edits against [Wikipedia's Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) as an editorial aid. Remove stock transitions, formulaic contrasts, inflated significance, vague attribution, repetitive summaries, and technical buzzwords that add no meaning. Prefer concrete subjects, direct verbs, consistent terms for the same concepts, and interpretations tied to the specific experiment. Treat detector scores as inconclusive about authorship. Cite inspected sources and tie every result to verified evidence. State exploratory status and qualifications, and disclose assistance accurately.
