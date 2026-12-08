# Mentor and peer review of the ICIT 2027 manuscript

**Review lens:** Computer science and engineering, with the standards of a reputable federated-learning journal. The revised manuscript targets an IEEE conference. The comments came from mentors and peers, not from an ICIT program committee. The verdict applies to the draft reviewed here.

## 1. Initial verdict — Major Revision

The one-round omission design and prospective replication support a conditional empirical result. The original proxy wording implies predictive validity, while the endpoint tests whether a particular sign implication admits counterexamples. Novelty lies in the matched audit and the documented observations, given established work on client influence and selection bias. A broader journal contribution would require evidence across independent participants or settings and a reproducible artifact accessible to reviewers.

## 2. Reviewer comments

### Major concerns

1. **State the research gap as a testable implication.** Federated client influence, robustness under heterogeneous data, and effects of selection bias are established topics. The draft should specify what the omission experiment adds. It tests whether a cost under own omission relative to peer omissions requires a positive change in later binary rejection. It does not evaluate general prediction accuracy, discrimination, or calibration of telemetry.
2. **Bound the sampling claim.** The same 24 participants are reused throughout. A seed-family event is the existence of at least one qualifying observation across four cohorts. Its frequency depends on that design and does not describe any individual client's risk or a participant population. The 768 client–seed observations from the replication are dependent within and across cohorts of the same seeds. Independent participant or dataset validation would matter for a broader journal claim.
3. **Specify which outcome each comparison identifies.** Peer omission is the matched accuracy reference. The all-client or plain-mean continuation is the policy reference for the interaction, which includes changes in soft weights and normalization for FLTrust. The historical interaction intervals include zero and are too broad for a directional mean claim. Neither experiment identifies natural mediation or ranks defenses. The 0.02 accuracy and 0.10 recurrence thresholds have distinct operational meanings.
4. **Place confirmatory and exploratory results in their proper order.** Lead with the prespecified recurrence event, seed-level denominators, and joint coverage. Present historical membership invariance, accuracy strata, and the prior rejection-asymmetry studies separately. The manuscript should state what remains observable when binary membership agrees across branches without inferring equality of models or weights.
5. **Make reproduction possible from a stable artifact.** The configuration freezes and independent checks support internal reproducibility. For journal review, provide a stable reviewer-accessible archive containing the exact protocol, data preparation details, configuration, and analysis. State its actual availability accurately in the current paper.

### Minor concerns

- Use “percentage points” for accuracy differences and distinguish a seed-family event from a client–seed observation.
- Define the robust-policy rejection indicator and use consistent notation for own and peer omissions. Keep the continuation interaction interpretation close to the equation.
- Indicate the basis for simultaneous coverage in the primary table caption and label historical table counts as exploratory.
- Present authors in IEEE template order with one affiliation and contact block per author. Check spacing and wrapping in the revised PDF.
- Put bibliography entries behind supported claims and cite datasets wherever they are discussed. Seventeen entries are cited in the revision. The number alone does not measure literature coverage.

### Specific line-level issues in the pre-revision body

| Original location | Quoted text | Reviewer concern and revision |
|---|---|---|
| Abstract, line 2 | “Does an honest client's rejection response indicate its omission-induced accuracy cost?” | This question sounds like a prediction study. The abstract now states the necessary-condition test and identifies the matched peer-omission comparison. |
| Introduction, line 11 | “It does not assert that existing papers make the invalid inferences considered here.” | Defensive framing assumes an implied criticism of prior work. The revision explains the relationship to client influence, validation weighting, and gradient scoring. |
| Implementation, line 16 | “The causal diagnostics are separately labeled variants, not silent baseline replacements.” | The wording belongs in development notes. The revision identifies the reference commit and the separately specified simulator protocol. |
| Methods, line 41 | “$G$ changes the entire future policy; it is not a natural indirect effect.” | The policies vary and $G$ summarizes the comparison. The revised text defines the interaction, the rejection indicator, and the pre- versus post-aggregation timing. |
| Results, line 52 | “Both frozen recurrence criteria pass.” | Checklist wording omits the quantitative comparison. The text now gives both lower bounds, the prespecified reference, and the inference unit. |
| Results, line 85 | “That particular BRAE counterexample does not transfer.” | The phrase obscures the count and endpoint. The revision states that all 32 FLTrust observations meeting the threshold had positive continuation interactions. |
| Prior-study discussion, line 96 | “the rejection-asymmetry positive-mean and equivalence criteria both fail” | Give the statistical reasons and keep the estimand distinct. The FSDD interval includes zero. The WISDM interval extends beyond the prespecified equivalence region. |

## 3. Submission revision

The revised source replaces the flagged text throughout the abstract, introduction, methods, results, discussion, and conclusion. It uses the same archived measurements and frozen criteria. The modular and standalone versions contain the same manuscript. The four author blocks follow the [IEEE conference template](https://www.overleaf.com/latex/templates/ieee-conference-template/grfzhhncsfqn/), with author order and contact affiliations taken from the existing source. Added citations support foundational federated averaging, robust median and trimmed-mean aggregation, selection bias under label skew, and the two datasets used in the prior rejection-asymmetry studies. The BOBA entry follows its [official proceedings record](https://proceedings.mlr.press/v238/bao24a.html).

## 4. Final checklist

| Section | Remaining check |
|---|---|
| Abstract | Check the conditional scope and numerical rounding in the rendered PDF. |
| Introduction | Check that the precise proxy implication remains the central gap. |
| Methodology | Confirm reviewer access to the frozen protocol and exact data preparation, especially for a journal submission. |
| Results | Confirm table widths and the seed-family denominators. Keep historical counts separate from the prospective endpoint. |
| Discussion | Keep external validity and artifact availability explicit. Broader claims require independent evidence. |
| Conclusion | Keep the recommendation to measure utility alongside rejection within the evaluated scope. |
| References | Verify that all 17 references render and resolve. Confirm the original ASFL-IoT proceedings status with the authors. |

The user reports that the earlier draft compiled in four pages. The revised title block and bibliography require a new Overleaf layout check. The journal review verdict describes scientific scope and does not prescribe a change from the current IEEE conference format.
