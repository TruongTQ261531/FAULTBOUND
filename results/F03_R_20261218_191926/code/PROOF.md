# Exact global bounds when the number of faults is unconstrained

This note is a candidate result with a proof and executable checks. Priority over all prior work is unresolved. See MATHEMATICAL_FOUNDATIONS.md for the V4 model and proof of the all-k reference.

## Target and reduction

For m ≥ 1 failed executions aligned by ID, let a_i and b_i be the two coordinates. Use one-based ranks and D = suite size for APFD, or twice the start time plus duration and D = twice total work for APFDc. Use a complete common suite, fixed outcomes, fixed serial durations and D > 0. Under a partition P, one equally weighted fault per block, the paired score of schedule A minus B is N(P)/(|P| D), where

    N(P) = sum over blocks G of [min_{i in G} b_i - min_{i in G} a_i].

The global maximum before division by D is U = max_P N(P)/|P|. For any rational threshold t define

    H(t) = max_P [N(P) - t |P|].

This continuous piecewise linear function is strictly decreasing because all slopes are at most -1. Its unique zero is U. Its sign decides the comparison with t, including equality. This fractional-programming step is classical.

## One scan for a threshold and witness

Choose j attaining the global minimum of b. Retain just one minimizer of a in each block other than the block of j, moving every other element of those blocks into the block of j. No other block loses its a minimum, no b minimum decreases, and the a minimum of the central block cannot increase. The number of blocks stays fixed. Thus some maximizing partition is a set S of singletons excluding j and one residual block. This reduction reuses V4.

Write d_i = b_i - a_i, g_i = max(0,d_i-t) for i ≠ j, g_j = 0. For a given S the penalized objective is

    b_j - t + sum_{i in S}(d_i - t) + max_{q outside S}(-a_q).

Maximizing over the pair (S,q) in either order is legitimate on this finite feasible set. For a fixed q, take all strictly profitable singletons except j and q. Consequently

    H(t) = b_j - t + sum_i g_i - min_q(a_q + g_q).

The minimizer q and that singleton rule construct a partition achieving the value. Every selected pair gives at most the best value and the maximizing pair attains it. A different minimum in the residual block cannot increase the value beyond the maximum. The decision needs O(m) arithmetic operations and O(1) additional scalars without materializing a witness. Explicit witness output takes O(m). For a normalized threshold τ use t = Dτ. Exchange a and b and negate to get the lower bound. No floating point search is used.

## Exact global optimization in worst-case linear arithmetic time

The g_i change at breakpoints d_i. The minimum in H may change between breakpoints. The algorithm does not assume otherwise. At a pivot p, evaluate H(p). If positive, the root is larger, so every d_i ≤ p is inactive at the root. Compress those into the minimum inactive a. If negative, the root is smaller, so every d_i ≥ p is active. Compress those into a count r, sum of d and minimum active b. The anchor j is always in the inactive minimum. Equality returns p.

The search invariant is that every subsequent pivot belongs to the current open bracket of U. Removed terms have their assigned form throughout that bracket. With C = b_j + sum of active d, A the inactive minimum, B the active minimum, the final function on the bracket is

    max(C - A - (1+r)t, C - B - r t).

Omit the second line if r = 0. Since U lies in this bracket, it equals the larger of (C-A)/(1+r) and (C-B)/r when both exist. The implementation picks the median of complete group-of-five medians by deterministic selection. At least 3 floor(floor(n/5)/2) remaining items are removed per iteration for n > 40. Small lists use a bounded sort. Summing the geometric scan and pivot costs gives O(m) comparisons and arithmetic operations and O(m) temporary storage. Rational bit lengths affect machine time. Reading and ranking the whole suite are separate costs.

The function interval returns both extrema. The function certificate additionally calls V4 for all k and verifies the two partitions, so its total complexity includes O(m log m). A fixed k, simultaneous consistency across many method pairs, overlapping faults, and repeated faults coupled across cycles are outside the global linear result.

## Prior art and falsification

- [Cheng et al., ISSTA 2024, §5.1.1](https://mir.cs.illinois.edu/~marinov/publications/ChengETAL24LongRTP.pdf) compares two mappings. The research question here concerns all admissible partitions of the same aligned failures for a given pair. This is not a rebuttal of their aggregate finding.
- [Dinkelbach, 1967](https://doi.org/10.1287/mnsc.13.7.492) covers the fractional-programming principle. [Blum et al., 1973](https://doi.org/10.1016/S0022-0000(73)80033-9) covers linear selection. Neither technique is claimed as new.
- [Eppstein and Hirschberg, Choosing Subsets with Maximum Weighted Average](https://ics.uci.edu/~eppstein/pubs/EppHir-TR-95-12.pdf) gives linear-time selection for a weighted-average subset objective. Compare its cardinality rule and additive objective with the mandatory residual minimum here. A direct reduction, or equivalence via other ratio or closure problems, would narrow the novelty claim.
- A credible contribution must identify what the residual-minimum identity and attaining counterexamples add for TCP. Test equivalence with existing optimization and partial-identification results and evaluate independent CI systems before claiming priority. Failure of an ML replay is not evidence of novelty.
