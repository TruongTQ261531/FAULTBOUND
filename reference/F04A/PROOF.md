# Minimum positive evidence for a strict paired ranking

Candidate result, 18 December 2026. The proof and tests concern a specific model. Priority relative to the literature is open.

## Decision problem

There are m ≥ 1 aligned failures. A partition models one fault per block, equal severity, no overlaps or hidden faults. Two schedules have the same complete suite, verdicts and serial execution costs. A failure receives its one-based rank for APFD or twice its midpoint time for APFDc. D is suite size or twice total work. To exclude a challenger with margin ≥ τ, let a be challenger coordinates and b be incumbent coordinates. For a partition P the normalized challenger advantage is

    [sum over blocks G of (min_G b – min_G a)] / (D |P|).

Set y_i = b_i − Dτ. Use rational scaling as necessary. A positive evidence edge asserts two failures have the same fault. A certificate is an edge set such that every partition respecting the assertions has strictly negative sum with y replacing b. We minimize the number of edges assuming every assertion in the chosen set is true. One spanning tree per component suffices, so the cost of an evidence partition E is m−|E|. This is an existential, counterfactual cost. Finding that its edges actually hold is a separate problem. All pairs are allowed, unit cost, no prescribed k, no negative constraints.

## Unconstrained threshold test

Write v=min y, A=min a, g_i=max(0,y_i−a_i), C=min_i max(a_i,y_i). The largest unnormalized penalized sum over all partitions is

    H = v + sum_i g_i − C.                                   (1)

Choose a central block containing an index j attaining v. In every other block keep only one a-minimizer, moving the rest to the central block. This cannot decrease the sum. For a central representative q attaining its minimum a, outside singletons may contribute all positive gains except j and q. Maximizing over q is exact since one can choose q jointly with the singleton set and let the actual central minimum be no larger. If g_j=0 the formula follows by minimizing a_q+g_q. If g_j>0 then C=v, and the singleton partition attains sum g, which upper-bounds any partition by the same reduction. This proves (1). A certificate succeeds iff H<0 after contracting each evidence component to its two independent minima. Contraction is exact since a coarsening takes the same minima.

If H<0 the answer is zero. If v≥A it is impossible, because putting all failures together remains feasible under any positive evidence. Below assume H≥0 and v<A.

## Packing lemma

From any evidence partition, pick the component containing an index of global minimum a. In every other component retain one y-minimizer and relocate all other members to the chosen component. This keeps the number of components and the edge cost unchanged. The chosen component retains its a minimum and its y minimum cannot increase. Every other component retains its y minimum and its a coordinate cannot decrease. Identify the before and after components by these roles. For every partition of the component indices, the new penalized sum cannot be greater. The maximum therefore cannot increase. In particular some optimum has one merged component Y containing a global a minimum, plus singletons. A tree on Y costs |Y|−1.

## Best component of a given size

Let B=v−A+sum g and h_i=max(0,y_i−C). Temporarily replace the a coordinate of the merged component by A, even when it does not contain the global minimizer. Its new y is w=min_Y y. This can only make certification harder. Its new C is min(C,max(A,w)) and its new positive gain is max(0,w−A). By (1) the resulting upper test is

    H_proxy(Y) = B − sum_{i in Y} g_i + min_{i in Y} h_i.       (2)

Thus a negative proxy suffices. For the packed optimum it is also necessary, since that component contains A. This equivalence concerns existence at a given cost. An arbitrary component may succeed even when its proxy is nonnegative.

Define L as the smallest number of largest gains whose sum exceeds B. Here B≥0 by H≥0 and C≥A, and sum g>B by A>v. No component of size below L can succeed in the proxy. Let P be these L indices, S their sum. The best value of sum g minus minimum h at size L is the maximum of

    S − min_{i in P} h_i
    S − min_{i in P} g_i + max_{q outside P}(g_q−h_q).

Indeed, designate an index q that pays the penalty, then maximize the sum of the other L−1 gains. If q is in P, P suffices. Otherwise swap out a smallest gain in P. Maximizing over both Y and its payer proves the formula even with ties. If either branch exceeds B, output that component at cost L−1. Otherwise add j minimizing y to P. This anchor has g_j=h_j=0 and is outside P because all selected gains are positive. The new value is S>B, at cost L. This proves optimality, and shows the anchor greedy rule is at most one edge above optimum. The greedy rule merges with j in descending gain order until the actual threshold test succeeds. It can terminate early.

The shortest prefix is selected without sorting. Pivot by deterministic median selection, total gains above the pivot, then retain only the larger half, finish inside the tie group, or commit the upper half and recurse on the smaller values after subtracting its mass. The active length at least halves per step. Group-of-five selection gives worst-case linear comparisons and arithmetic operations. One scan chooses the optional exchange. Memory is O(m) including output. Bit complexity depends on input precision. The separate Fenwick reference sweeps components by their first index in increasing y order and asks how many of the largest suffix gains cover the residual threshold. It costs O(m log m). Computing the entire graph of sufficient pairs is a separate O(m²) step.

## Why positive evidence is different from an adaptive query budget

Assume k=1 and k=m agree strictly, yet a reversing partition exists. For any one pair query, the yes branch contains k=1 and the no branch contains k=m. One branch also contains the reversing partition. No single binary pair query guarantees a decision on both branches. More generally the same lower bound applies to any fixed collection of candidate queries if some reversing partition answers them all like either endpoint. A vertex incident to every sufficient pair involving it must be singleton in every reversing partition. Being singleton alone need not imply reversal.

## Claim boundaries

The underlying max-over-partitions identity is inherited from F03-R. Contraction, deterministic selection, one-exchange optimization and same-cluster queries have established precedents. The candidate contribution is the packing reduction, minimum positive evidence result and exact additive-one guarantee in this paired ranking problem. Do not claim a first algorithm without a deeper equivalence search. The generalization to a restricted evidence graph, unequal evidence costs, overlapping causes, evidence errors, or an adaptive oracle is unproved.
