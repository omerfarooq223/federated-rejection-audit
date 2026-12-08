# Diagnostic transfer: prospective plan (26 November 2026)

Authorized follow-up to CURRENT_PAPER_ASSESSMENT.md. Reframe the paper around what rejection/omission diagnostics identify, preserve all failed decisions, show decision-impact comparisons, and test transfer to one published method. This is an exploratory operator transfer, not another attempt at either failed confirmation or a defense proposal.

## Source contract, fixed before training

FLTrust, Cao/Fang/Liu/Gong, NDSS2021, DOI10.14722/ndss.2021.24434. Inspected official18-page PDF and author-linked `https://people.duke.edu/~zg70/code/fltrust.zip` (nd_aggregation.py and test_byz_p.py). Archive SHA25607b68bfe246968e6247dd73e34121439a9c810c093fb6b6f17d22d8ba0f3028f; PDF SHA256e569fcd8047337c74f7d00802419c840cf926bd13978a471ee0df21c72f4d8a5. Algorithms1/2 as printed return a descent displacement and then subtract it. The released code instead computes gradients and subtracts the aggregate. We use the author-code gradient sign, ReLU cosine, root-norm normalization, and its explicit1e-9 denominator guards. Root is not itself an extra contributor. Zero scores/zero norms yield a zero update under these guards, recorded explicitly. Scores are recomputed every round; no persistent trust.

One mean-cross-entropy gradient per32 distinct sampled client records per round (Rl=1; no optimizer momentum); server gradient uses all60 root records,10/class. Mean-loss normalization is explicit; this is not a reproduction of MXNet's loss-reduction scale or published scores. Float64 server geometry/accumulation and float32 CNN parameters are declared adaptations. Strong convexity/IID theory does not apply to this heterogeneous CNN study.

Root records come only from training windows of development IDs1..6, chosen from records unused by the fixed development client subsets. Same cached source data, non-overlap checks, train-only channel scaling and CNN as RC5. External IDs7..30 are disjoint from root/development. Root is clean privileged server data; FLTrust is not knowledge-matched to BRAE and no across-method superiority ranking is warranted.

## Development, fixed before outcomes

Seed2026112605, root seed2026112606. Grid learning rate{.05,.1}, warm-up{120,240}, two policies(FLTrust/plain mean). Select highest minimum of the two mean-client validation accuracies; ties prefer fewer rounds, then lower lr. Gate≥.60. No test predictions. Stop if gate fails; do not expand the grid to force a pass.

## External design, fixed before outcomes

Reuse four fixed six-person RC5 evaluation cohorts (not a new population).16 fresh seed families; seed list and sampling-conditioning probability frozen in config after development, before any external trajectory. Each case warms with native FLTrust, then applies common ordinary-mean full-cohort and all six equal-count one-client omissions at a fixed fork. Cross seven assignments with ten rounds of FLTrust or ordinary-mean continuation:14 arms,64 cases. Every client computes/remains online and honest. Root gradients are available in both continuations; mean policy does not use them. Keep all zero-norm, all-zero-score and poor-accuracy cases. No trigger selection/replacement or expansion.

Primary descriptive G=mean over horizons1..10, all24 clients and4cohorts of U_FLTrust−U_mean; U=mean other-omission accuracy−own-omission accuracy. Experimental unit is one seed family. T=own-omission zero-score indicator−mean other-omission indicator; mean-arm scores are shadow diagnostics. Report sign disagreements and .02 operational accuracy reference, not a validated clinical/demographic harm margin. G compares entire continuation rules (weighting, normalization and zero support), not a pure binary gate effect or natural mediation. Entire-policy reference accuracy is separate. Conservative95% empirical-Bernstein interval on range[-2,2], conditioning-adjusted q frozen upfront. No positive/equivalence acceptance rule and no narrower replacement interval. Study can establish finite counterexamples even if mean G is uncertain; absence does not prove equivalence.

CPU4 threads,64 cases, anticipated20minutes/below0.7GiB RAM; no GPU needed. Preserve source/config/environment/logs/status/indices/parameter and batch hashes, all traces and failures. Test operator sign/guards/formula, root separation and RNG/state invariance; audit all rows and independently recompute contrasts; replay selected first-seed cases. Do not repeat unchanged original tests or compile TeX. Revise scientific scope based on all outcomes; never promise acceptance.
