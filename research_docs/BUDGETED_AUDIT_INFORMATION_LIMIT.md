# A range-only information limit for the paired audit

26 November2026. Scope: arbitrary fixed accuracy matrices A^B,A^M∈[0,1]^{N×N}; target G from the earlier derivation. Querying omission j reveals the entire paired column. The procedure may use independent randomness and choose subsequent queries using only previously revealed columns. Side information is fixed and is not assumed to restrict the feasible matrices. It must cover G with probability≥1−alpha for EVERY such pair of matrices, over its query/randomization design. This is a worst-case design-coverage requirement, not coverage averaged over a distribution of people or seed groups.

## Proposition

At any actual matrix pair, if expected distinct queried columns≤k, every interval procedure satisfying the above uniform validity has

E[halfwidth] ≥ (2/N) max(0,1−k/N−2alpha).

A fixed k-column sample is a special case. This is a derived application of standard indistinguishable-alternatives reasoning; first-ever novelty is not asserted. It does not say the earlier empirical point estimators are poor.

## Proof

At the actual matrices, the sum of column inclusion probabilities is the expected number of distinct queried columns,≤k. Choose j with inclusion probability≤k/N. Let E be the event that j is never queried; P(E)=p≥1−k/N.

Construct two alternative matrix pairs by keeping every other column fixed. In column j, set D^-_ij=−1 off the diagonal and D^-_jj=+1, and reverse those signs for D^+. These D values are realized by A^B=max(D,0),A^M=max(−D,0) in that changed column. Their column contributions C_j are−2 and+2, so their targets differ by4/N.

Couple all three executions with the same internal random seed. On paths that never query j, every reply and subsequent querying decision is identical. The miss event and its probability p coincide under both alternatives and the actual matrix pair. Global failure probability under either alternative is at most alpha. Restricted to E, the probability that either target is not covered is therefore at most2alpha by a union bound. With probability at least p−2alpha, the interval issued on the actual miss path contains both alternative targets. Its width on those paths is at least4/N. Taking expectations and dividing by2 proves the claim. This applies to randomized intervals as well as deterministic ones. No independence between omission-pair edges is assumed.

For the original target with N=6, alpha=.05:

| Expected paired-column budget k | Branch cost2k | Necessary mean halfwidth lower bound |
|---|---:|---:|
|2|4|.188888889|
|3|6|.133333333|
|4|8|.077777778|
|5|10|.022222222|
|6|12|0|

Thus the .02 expected-halfwidth target cannot be certified at half budget in this range-only model. Even k5 has a floor slightly above .02. These are NECESSARY bounds, not achievable interval constructions. The original completion interval's halfwidth1 at k3 need not be optimal.

## What this does and does not settle

- A sharper variance-sensitive inequality cannot bypass a genuine indistinguishability limit under the same unrestricted matrix model and uniform validity promise.
- A narrow t/bootstrap interval can appear useful on recorded cases while lacking this uniform guarantee. Empirical retrospective coverage and certified coverage are different properties.
- Conformal coverage of a random future case is a different, marginal promise requiring suitable exchangeability/calibration. It is not a replacement for the frozen per-case requirement.
- The proof does NOT establish that the extreme alternative matrices are jointly realizable by the accepted BRAE/CNN training program. Verified dynamical/stability constraints or other observation channels could restrict the matrix class. No impossibility for all FL auditing methods is claimed.
- It concerns only this controlled G, not per-client G_i, natural mediation, demographic effects or full-policy security.

## Independent numerical certificate

The finite submodel consists of one actual pair plus both extreme alternatives for every column (13 worlds at N6). Enumerate all20 k3 subsets. A world whose modified column is observed may report its exact target for free; impose coverage .95 for the actual world and at least .45 missing-event coverage for each alternative (the other.5 comes free). At the shared observations, allow any randomized interval with endpoints among the13 target values, plus an empty zero-width option. Minimize mean width over these choices using linear programming. Snapping any interval to the convex hull of the submodel targets it contains cannot increase width, so these endpoint choices do not artificially raise the submodel optimum. The LP is a necessary bound on an honest procedure, not an operational interval or a model of real FL outcome prevalence.

All 192 actual matrices are tested against this submodel. An independent audit checks the primal probability/coverage constraints, dual feasibility, complementary objective agreement and the analytic lower bound. Conclusions are restricted to this finite-model/coupling proof; no new manuscript theorem claim is made pending broader novelty/author review.
