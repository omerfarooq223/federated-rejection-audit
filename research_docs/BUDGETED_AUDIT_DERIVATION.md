# Budgeted interaction estimator: mathematical contract

26 November 2026. This is an application of standard finite-population sampling/U-statistics, not a first-ever estimator claim. Condition on one completed case's fixed counterfactual accuracy matrix, cohort, seed, fork and horizon definition. The target G is a controlled continuation-rule interaction; neither identification of natural mediation nor a human-population effect follows.

## Target and observation model

D_ij∈[-1,1] is the difference of the two continuations' time-averaged accuracies for evaluated client i after omission j. Two runs reveal one full column D_:j, assuming all client metrics are available; privacy-preserving measurement is outside scope. All branches start from the same fork with coupled exogenous events. Optional full-reference trajectories are irrelevant to this target.

Writing E_ij=D_ij−D_ii, G=Σ_{i≠j}E_ij/[N(N−1)]. Swapping sums gives G=mean_j C_j with C_j=Σ_{i≠j}D_ij/(N−1)−D_jj. This identity must match archived all-client mean G exactly.

## Two unbiased estimators

For S sampled uniformly among k-subsets, E[1(j∈S)]=k/N, hence E[mean_{j∈S}C_j]=G. Its design variance is (1−k/N)S_C²/k, where S_C² has denominator N−1. The sample-variance plug-in estimate is unbiased for this variance but a t interval is not thereby distribution-free valid.

Let h_ij=(E_ij+E_ji)/2 for i<j. Then G=mean_{i<j}h_ij. Each unordered pair belongs to S with probability k(k−1)/[N(N−1)], so the average kernel over the C(k,2) selected pairs also has expectation G. It costs the same2k branches because columns are shared across pairs. Do not treat C(k,2) pair values as independent observations or multiply the training budget by that pair count.

Adding any row offset r_i to D_ij leaves E_ij and the kernel estimator unchanged. It changes C_j by [Σ_i r_i−N r_j]/(N−1), which averages to zero over all j but adds sampling variability. This explains a possible benefit of within-client contrasts; it is not a universal variance-ordering theorem.

Counterexample to uniform dominance: N=4, diagonal0, symmetric off-diagonal entries D01=1,D02=−1,D03=0,D12=0,D13=−1,D23=1. Every C_j=0, so the column estimate is exact at any budget, while the k=2 kernel takes−1,0,1. The candidate can be worse. Include this contract test.

## Valid uncertainty without hidden oracle access

For observed columns S, their contribution to G is b_S=(1/N)Σ_{j∈S}C_j. Each missing column contributes at most2/N in absolute value, giving the deterministic completion interval [b_S−2(N−k)/N,b_S+2(N−k)/N] intersected with[-2,2]. This is a100% completion bound for any bounded missing matrix, not a claim of a calibrated95% model.

For the paired-column mean, use the two-sided original Serfling bound with declared range width4 and alpha=.05. Its intersection with the completion bound has at least95% design coverage under uniform sampling of k columns. Both point estimators can use this confidence set because they reveal the same columns and target the same G; it is not claimed to be centered on the kernel estimate. Full k=N evaluation is exact. No observed full-population min/max/variance may replace the declared range.

For independent policy subsets, each policy column value lies in[-1,1]. Apply the same construction separately with alpha=.025 per policy, then difference intervals. Union bound gives at least95% coverage. Do not interpret these design intervals as uncertainty across seeds or people.

Source attribution: Bardenet & Maillard, Bernoulli21(3),1361–1385,2015, DOI10.3150/14-BEJ605, https://arxiv.org/pdf/1309.4029. The inspected Section1 explains the original Serfling factor1−(k−1)/N; the improved theorem is not substituted silently. Basic expectation/summation arguments above are derived explicitly. No new concentration theorem is claimed.

## Falsifiable boundary

With only six clients, known-range intervals can stay broad even when average point error is small. A successful point approximation does not establish a useful certified audit. The fixed pilot reports this distinction and stops at its frozen conjunction; no old confirmation criterion, registered sample or manuscript result is altered.
