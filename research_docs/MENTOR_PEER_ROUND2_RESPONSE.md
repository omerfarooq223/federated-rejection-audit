# Mentor and peer response for the ICIT 2027 manuscript

30 November 2026. The revised source is \`ASFL-IoT-Research/paper/icit2027_standalone.tex\`.
The comments below came from mentors and peers. They are not an official ICIT
program-committee review. The recommendation in the supplied comments is a
subjective Weak Accept for ICIT.

| PDF comments | Response |
|---|---|
| 1–4 | Retained the bounded title. The abstract defines the buffered two-point threshold, names the six replay arms, and reports 7/39 UCI-HAR natural triggers with qualifying costs. The introduction states the empirical and practical contributions. |
| 5–9 | Packaged the simulator, dated protocols, raw inputs, split counts, source and case hashes, and prediction outputs in a local reviewer supplement. The manuscript states the five equal-weight fork updates and training-only normalization, explains half-window deduplication and per-class sampling, and describes the new fixed four-stage CPU pilot. The design uses honest clients and synchronous rounds. |
| 10–14 | Clarified peer and full-cohort references and the ordinary-mean FLTrust fork. Retained conditional seed-family inference, full trace multiplicities, the four mixed-group ranges, and both fresh match denominators. The collision argument applies to realized matched trace pairs. |
| 15–20 | Documented bootstrap denominator handling and 10,000 effective draws. Clarified exact-one conditional BRAE inclusion swaps. Verified one prediction per test row and disjoint seed/cohort training folds. Added all four model baselines, both holdouts, prevalence, fixed-budget precision/recall, and paired seed-cluster intervals. The paper retains the FLTrust, FSDD and WISDM collision search results. Witness seed IDs, cohort membership, and the hash of all 360 decisions are included in the archived results. The witness plot retains distinct line styles and markers. |
| 21–26 | All 13 FSDD natural triggers concern one speaker (median 5.24 pp, range 3.04–29.16 pp). Independently verified the original conservative intervals and added seed SDs and descriptive paired t intervals in the text. The artifact includes seed values, percentile bootstrap intervals and a distribution plot. Reported loss magnitude and signs on all historical rows. Ran four fixed forks and reported the validation-stability condition and high-reference-accuracy counts. The conclusion distinguishes monitoring observed trajectories from estimating replay costs. |
| 27–30 | Retained Chen et al.'s verified DOI. No public proceedings identifier for the precursor was verified, so the reference remains author-provided and qualified. The manuscript describes what is reused from ASFL-IoT and what is newly evaluated. Added the compact telemetry table. ICIT currently specifies an IEEE two-column PDF of at most six pages; the final Overleaf page count and CMT anonymity and artifact policy remain to be checked. |

## Results and interpretation

- The study completed 32 seed–cohort cases, each forked at 21, 41, 61, and
  121 on an uninterrupted native BRAE warm-up trajectory. Each fork used six
  matched omission arms and a full-cohort reference over ten subsequent rounds.
  The frozen pilot reused four disjoint UCI-HAR cohorts and drew eight fresh
  seed families. The final analysis checked all 53,760 outcome rows.
  A first-case exact replay verified outcome rows and fork, minibatch, and
  data provenance. The CPU run took approximately 191 seconds with four
  single-threaded workers. The first summary attempt reached JSON serialization
  but failed on a NumPy integer. Its output and error are retained. The corrected
  summary used the same raw results and a new directory.
- The counts of qualifying costs and misses at successive forks were
  6/2, 17/6, 15/12, and 20/13. At 121, the 13 misses include two
  observations with reference accuracy at least 0.8. There were three
  complete-trace groups with mixed labels. Only five of 32 cases met the
  validation stability diagnostic at 121. Later training was insufficient
  to establish convergence for this panel.
- The conservative mean-interaction bounds use the range of the difference between
  the two matched accuracy costs (\`G\` in [-2,2]) and the
  original distinct-seed correction. Conversion to percentage points multiplies
  by 100. BRAE's clipped bounds stay [-132.0,132.3] pp and FLTrust's stay
  [-200,200] pp. The descriptive seed-family bootstrap gave [0.012,0.270]
  and [-0.053,0.200] pp, respectively. The paired t interval crosses zero for
  both, and neither descriptive interval replaces the frozen conservative
  interval. Equivalence is unresolved.
- The paired telemetry intervals share seed resamples between predictors and
  keep the observed out-of-fold fits fixed. They quantify descriptive
  variation within the historical panels. In joint holdout, AP differences
  were positive for both rules, while MAE increased. The FLTrust intercept
  retains the lowest MAE on that fixed joint-holdout panel.

## Outstanding submission items

The audit scope remains all-honest and synchronous. Adversarial participation
and transfer to a third rule remain untested. Final Overleaf pagination and
coauthor approval are pending. The current public site lists federated learning
under Smart Computing and Optimization and gives 14 December 2026 as the
submission deadline. The public instructions do not specify blind-review
handling of author metadata or artifact attachments. The local package is
author-review material; check the actual CMT instructions before sharing it.

Sources: [ICIT scope](https://icit.nu.edu.pk/),
[submission instructions](https://icit.nu.edu.pk/cfp), and
[dates](https://icit.nu.edu.pk/important-dates).
