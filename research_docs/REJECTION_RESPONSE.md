# Response to the simulated conference rejection

29 November2026. This records the completed revision and a second internal review. The reviews are simulated assessments by the authoring assistant. They are not external committee decisions.

## Ranked response

| Rank | Criticism | Concrete change and affected text | Current status |
|---|---|---|---|
|1|The contribution lacks a consequential evaluation decision.|Introduction now defines a hypothetical positive-rejection-only accuracy review queue. The new Audit-Prioritization and Magnitude Analysis subsection states the rule, qualifying costs, and matched random reference. Results quantify captured/missed costs and their magnitudes.|Decision consequence quantified; overall novelty/significance remains reviewer judgment.|
|2|Both rules reuse a single UCI-HAR panel.|Frozen external FSDD and WISDM protocols completed16fresh seeds each, six-client equal-count omissions, H10, unchanged native BRAE. External Dataset Protocols and Missed Costs and External Replication report all outcomes and learning quality.|Additional data/protocol evidence supplied. Participant-population and deployment claims remain outside the measured scope.|
|3|The result hides magnitude and the correct denominator.|New cost table has qualifying-cost denominators, missed counts/fractions, median and maximum missed costs. UCI-HAR misses15/26 and15/27 with median4.15/3.53pp, maxima21.59/9.09pp.|Resolved for the evaluated panels.|
|4|The .02/.10 references have limited interpretation.|Methods retain .02 as an operational accuracy difference and .10 as the fixed conditional seed-event reference. Fresh accuracy-margin sensitivity gives the complete missed/qualifying grid at .005,.01,.02,.05. Full tolerance grid retained in analysis.|Sensitivity supplied; application-specific harm calibration still requires an application. No threshold was retrospectively changed.|
|5|Reviewers cannot access the study artifact.|Prepared a curated reviewer archive containing processed data/notices, native source, frozen configurations, raw traces, analyses, and exact replay instructions. Hash verification and extraction-based analysis/training checks are recorded.|Local artifact ready. Delivery through the submission system or an explicitly approved archival upload remains necessary for external reviewer access.|
|6|The membership-invariant result lacks a concrete example.|Added a native vector trajectory plot for the first lexicographic qualifying historical observation, seed95064109/cohort0/participant14. Its mean cost is3.13pp. All later cohort membership matches across arms. The focal client is rejected in all plotted rounds, explicitly exposing the binary-saturation boundary.|Measured example supplied, with deterministic selection and saturation disclosed.|
|7|Seed-family and client-level units are easy to conflate.|Primary table labels its seed-family event. Cost table uses explicit qualifying-cost denominators and dependent-observation captions. Both event scopes are stated, including the external single-cohort versus UCI four-cohort distinction.|Definitions and table units revised.|
|8|The broad mean-interaction intervals distract from the primary question.|Kept the historical counts in Secondary Continuation Check, stated that mean intervals include zero, and retained detailed interval estimates in the source supplement/full draft.|Secondary role made explicit; no positive mean-interaction claim added.|
|9|Earlier FSDD/WISDM rejection-asymmetry studies interrupt the argument.|Replaced the discussion's detailed interval digression with a concise pointer to the preserved studies and their unmet criteria. The new external experiments use the accuracy-cost endpoint.|Main narrative now follows the proxy-audit question. Old results remain in the full source/archive.|

## New measured results

| Panel | Qualifying costs | Missed by positive-rejection-only review | Median missed cost (pp) | Maximum (pp) |
|---|---:|---:|---:|---:|
|Fresh UCI-HAR/BRAE|26|15 (57.7%)|4.15|21.59|
|Fresh UCI-HAR/FLTrust|27|15 (55.6%)|3.53|9.09|
|New FSDD/BRAE|21|13 (61.9%)|3.56|6.16|
|New WISDM/BRAE|7|6 (85.7%)|3.52|7.36|

A qualifying cost uses U>=.02+1e-12, with a missed case having T<=1e-12. The UCI panels have384client–seed observations each, and the external panels96each. These are dependent finite-panel descriptions. The review rule is hypothetical reporting/validation prioritization after computing matched branches. No reduction in training cost is claimed.

The BRAE queue captures11costs among34flagged observations versus2.30expected for a same-size random review set. FLTrust captures12among162 versus11.39expected. Thus the experiment measures both enrichment and omission. It does not assert that rejection contains no useful information.

External FSDD and WISDM any-client events occur in11/16 and6/16seeds, with one-sided97.5% lower bounds .4134/.1520 under their conditional seed/cohort models. These externally specified studies have no added pass threshold. The source protocols use different models, cohort sampling, warm-up, and test sets. FSDD's mean own-omission accuracy .5772 and WISDM's .7017 are reported. No new positivity claim for meanG, human-population rate, adversarial security or model-mediated exclusion is introduced.

## Rewrites in the submission source

The abstract now states the review-queue question and reports missed costs with qualifying denominators. The introduction specifies the resulting evaluation judgment. Methods define the review rule and its matched random reference. Results lead with the existing prospective recurrence, then show the decision consequence, external protocols, and illustrative trajectory. Discussion retains conditional inference, varying learning quality and the distinction between binary membership and continuous weights. The standalone source embeds the17cited bibliography entries and the measured vector figure. IEEE author blocks retain all four authors and their existing shared affiliation/contact details.

## Verification

Both new16-case studies pass the full native geometry/weights/staleness/provenance audit and exact first-seed replay. They contribute11520outcome rows and12672event rows. An independent standard-library calculation verifies all48fresh cost/margin/tolerance summaries. It reads UCI's canonical audited client contrasts and reconstructs the external means directly from raw outcomes. Earlier UCI recurrence criteria and their source/data remain frozen. The new config metadata receipt identifies an inherited legacy frozen_utc template field and preserves the new pre-training fingerprints.

The measured figure uses audited historical outcomes and a documented post-hoc selection rule. Its PGFPlots coordinates are embedded in the standalone file. The user will check plot placement, author wrapping, table widths and the six-page limit in Overleaf. Source checks do not determine those PDF properties.

## Revised passages for the nine issues

### 1. Consequential decision

> Fed-Influence estimates the effect of an earlier client contribution on subsequent models~\cite{fedinfluence2021}. FedVal uses server-side validation to weight contributions~\cite{fedval2023}, and FLTrust uses a root gradient to score and normalize client gradients~\cite{cao2021fltrust}. We evaluate a specific audit-prioritization decision. If only clients with a positive omission-induced rejection contrast receive follow-up accuracy checks, how many above-reference accuracy costs fall outside that review queue? This question tests a specific implication of binary rejection telemetry. It leaves open the predictive value of richer telemetry, including continuous scores and aggregation weights.

### 2. External evaluation

> Two additional prospectively specified studies use 16 fresh seeds each. FSDD provides six speaker clients~\cite{fsdd}. Recording indices 0--4 are held out, and each client trains on ten utterances per digit from the remaining recordings. Inputs concatenate the means and standard deviations of 32 log-mel bands. WISDM provides 20 eligible participant clients~\cite{kwapisz2010}. Source-order 60/20/20 splits use 100-record boundary gaps, followed by disjoint 100-record windows represented by 20 acceleration features. Six participants and 64 training windows per client are sampled for each seed. Scaling fits training records only in both protocols.

### 3. Denominators and magnitudes

> Table~\ref{tab:costmagnitudes} gives the cost denominators and magnitudes. On the fresh UCI-HAR panel, positive-rejection-only review misses 15 of 26 qualifying BRAE costs and 15 of 27 FLTrust costs. Median missed costs are 4.15 and 3.53 percentage points, respectively. The largest are 21.59 and 9.09 points. The rule flags 34 of 384 BRAE observations and captures 11 costs. A matched random review set would capture 2.30 costs in expectation. For FLTrust, the rule flags 162 observations and captures 12 costs, compared with 11.39 expected under matched random review. Thus the binary review rule can enrich a review queue while leaving substantial costs outside it.

### 4. Threshold sensitivity

> The fresh UCI-HAR accuracy-margin grid gives missed/qualifying counts of 43/62, 32/48, 15/26, and 4/9 for BRAE at 0.005, 0.01, 0.02, and 0.05, respectively. FLTrust gives 56/94, 33/59, 15/27, and 3/6. These descriptive checks show how the measured decision consequence changes with the accuracy reference. The choice of 0.02 remains an operational threshold. A separate historical analysis uses full-cohort reference-accuracy strata of all observations, at least 0.6, and at least 0.8.

### 5. Reproduction access

> All 128 UCI-HAR cases and 32 external cases pass raw-data audits. Two preselected UCI-HAR cases and one first-seed case per external dataset replay exactly. A reviewer artifact contains configurations, processed data caches and notices, raw traces, analysis scripts, and replay instructions. Delivery to reviewers requires the submission system or an author-approved archival location.

### 6. Concrete trajectory

> Across 161280 historical outcome rows, 33 qualifying BRAE observations have identical affected-client binary decisions across all omission arms in each later round. For 23, every client has identical later membership. Only two qualifying FLTrust observations have identical affected-client decisions, and none has identical whole-cohort membership. Figure~\ref{fig:proxyexample} shows the first lexicographically selected historical example. Its constant rejection illustrates a saturation boundary of binary telemetry.

### 7. Unit of inference

> A family met the primary event definition if at least one client in any of its four cohorts had $\bar U_i \geq 0.02+10^{-12}$ and $\bar T_i \leq 10^{-12}$ under the robust continuation. The 0.02 accuracy difference is an operational reference, and the numerical buffer separates borderline values from the primary count. The inference unit is the seed family, which contributes one Bernoulli observation. We use one-sided 97.5\% Clopper--Pearson lower bounds for each rule, giving at least 95\% simultaneous coverage by the union bound under the stated seed model. The prospectively specified recurrence criterion requires both bounds to exceed 0.10. The estimand is the probability of at least one qualifying observation in a seed family on these four fixed cohorts. The configuration and analysis protocol were fixed before training.

### 8. Secondary interaction

> In the historical UCI-HAR panels, 61 of 286 positive BRAE costs and 22 of 171 positive FLTrust costs had nonpositive continuation interactions. A positive omission cost therefore requires a matched continuation comparison before attribution to continued robust aggregation. Conservative historical mean-interaction intervals include zero under both rules. The detailed estimates remain in the source supplement.

### 9. Earlier endpoints

> The detailed source supplement retains the earlier rejection-asymmetry studies, including the unmet positive-mean and equivalence criteria. Their distinct endpoints motivated the subsequent accuracy analysis.

## Phase4 — Reviewer1 after revision

**Recommendation: weak accept for a bounded empirical conference contribution, contingent on reviewer artifact access and page compliance.** The revised submission quantifies the review decision, supplies missed-cost magnitudes and denominators, adds two external datasets, and provides an explicit trajectory and reproduction package. These changes address the main evidential and presentation objections in the earlier review.

**Remaining grounds on which a strict reviewer could reject**

1. **Contribution significance.** The Introduction offers an empirical assessment of a simple binary indicator. A reviewer may judge this incremental despite the quantified consequences and three dataset protocols. A rewrite cannot turn it into a new aggregation algorithm or establish theoretical priority.
2. **Validation scope.** External Dataset Protocols adds known-person benchmarks and one MLP configuration, with moderate FSDD accuracy. The paper still evaluates finite controlled panels. A reviewer seeking deployment or population evidence would require a different validation scope.
3. **Artifact delivery.** Discussion identifies a prepared artifact, but a local ZIP alone does not give an external committee access. The delivery channel must be finalized for the actual submission.
4. **Rendered compliance.** The previous four-page PDF predates the external experiments, expanded table and figure. The revised layout must be checked against the six-page conference limit in Overleaf.

No external reviewer score or acceptance is guaranteed by this internal reassessment. The scientific additions remain conditional on their stated protocols.
