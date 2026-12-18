# Algorithms and cost model

See [proof of the reduction](F04C_MATCHING_THEOREM.md), [code](../../src/f04c), [tests](../../tests/f04c). Use exact signed integers for thresholds and fractions for ratios. Here n counts contracted failures, r core vertices, m=n−r outsiders and e conflict edges. The implicit sweep and cover DP are additional results of this investigation.

## Sorted assignment and an implicit alternative

Sort both sides by b. Let x be a row, y a column coordinate and d the column offset max(q a,q y−p). For x≤x′ the difference (x′−y)⁺−(x−y)⁺ is nonincreasing in y. Consequently C(x,y)+C(x′,y′) ≤ C(x,y′)+C(x′,y) for y≤y′. Column terms cancel. This is Monge, anti-Monge upon reversing one order. Equal coordinates do no harm. Every crossing can be uncrossed without loss. Leftmost row minima are monotone in every submatrix. SMAWK-style row minima alone cannot enforce column capacity (even identical rows can prefer the same column).

For m≥r the sorted subsequence recurrence either skips column j or matches it to the last row i of the prefix and uses the preceding prefixes. Restrict to 0≤j−i≤m−r for prefixes that can finish. This takes O(r(m−r+1)) cells with byte decisions for reconstruction. Materializing C still costs O(rm). If m<r all outsiders are retained and full assignment can be bypassed. Generic Hungarian with r dummies costs O(r²(m+r)) time and O(r(m+r)) space including the matrix.

**Implicit sweep proof.** Assume m≥r. A sorted injection pairs the k-th selected column with row k. Across a gap of length L between consecutive distinct coordinates let s be the count of selected columns to the left and h the count of rows there. Exactly max(0,s−h) selected columns cross the gap toward a later row. Thus their total hinge cost is the sum of qL max(0,s−h) across gaps. Handle coincident events at zero distance.

At a sweep boundary let F(k) be the minimum offset plus gap charges so far for k selected columns from the prefix, including partial selections k>r with artificial charges (these cannot affect smaller k). Maintain its nondecreasing first differences, each tagged by a column, with the invariant that the first k tags give an optimum. Start with F(0)=0. At a column with offset d, the update min(F(k),F(k−1)+d) inserts d into the sorted differences. Either the first k old tags remain or the first k−1 gain the new tag. Across a gap the differences after h increase by qL, preserving order and tags. A row just advances h. This proves the invariant by induction. Tied marginal values may be ordered consistently by ID, including at insertion. At the end the first r tags solve the rectangular assignment.

In matching.sweep a max-heap holds the first min(h,columns seen) differences. A min-heap stores the others minus q times the current coordinate, making gap updates implicit. A new column may displace the boundary maximum. A row may promote the minimum waiting entry. At most a constant number of heap operations per event gives O(n log(n+1)) time including sorting and O(n) space. The solver then builds only the retained r by min(r,m) entries. Neither total monotonicity nor this sweep applies to an arbitrary forbidden-edge matrix. The abstract operations are a discrete convex marginal-cost DP, not a claim to have invented slope-based optimization.

## Joint ordered recurrence

Let L be the mask of unprocessed core vertices. Anchor its least bit h in sorted b order. In any partition its block S has row h. Enumerate independent S contained in L containing h. Let f(L,t) allow sorted retained columns from t onward. For empty L the value is zero. For a nonempty L take the maximum of

    skip:       f(L,t+1)
    bare S:     q(b_h−A(S))−p + f(L minus S,t)
    assigned S: q b_h−p−C[h,t] + f(L minus S,t+1).

At the end only bare transitions remain. Assigned terms no better than bare can be omitted. Uncross the injection on the chosen rows for a fixed partition, then remove nonprofitable assignments. This preserves optional optimality and leaves increasing columns. Conversely each DP path defines such a partition and assignments. Induct on remaining columns and mask size. Use two score layers and persistent path tuples. Add baseline and reconstruct as in the theorem. Negative scores are allowed.

Construction of sorted vertices, independent masks and cached anchored arcs takes O(n log(n+1)+e+r2^r+3^r) time. Per residual mask scan at most its anchored submasks or a shorter precomputed independent list. Total possible anchored arcs is (3^r−1)/2. For s retained columns the DP costs O((s+1)3^r) time, O(3^r+(s+1)2^r) words including arcs and surviving path nodes. Reconstruction, including membership and witness verification, costs O(n+r²) time and O(n) extra output space. The incremental per-threshold comparison follows.

| Selector | Extra time before DP, excluding reusable sorting/arcs | s upper bound | Additional space including costs |
|---|---|---|---|
| All | O(n+rm) | m | O(n+rm) |
| F04-B prefix implemented here by heap / sorting | O(n+rm log(r+1)) / O(n+rm log(m+1)) | min(m,r²) | O(n+rm) |
| Hungarian | O(n+r²(m+r)) | min(m,r) | O(n+r(m+r)) |
| Ordered matrix | O(n+rm) | min(m,r) | O(n+rm) |
| Marginal sweep | O(n log(n+1)+r min(m,r)) | min(m,r) | O(n+r min(m,r)) |

The original F04-B benchmark also uses its original transitions, including overlap scans and tuple copying. The same-DP prefix ablations isolate selection. A generic uniform-matroid singleton representative against at most r−1 forbidden outsiders is just the first r by one weight ordering. Repeating per row gives the same prefix union. Universal row exchange exploits the joint injection objective. It does not preserve exclusion of an arbitrary subsequently forbidden set of columns.

## A different parameter, vertex cover

Let X cover all edges, k=|X|. Remaining vertices form an independent set I, but can have different neighborhoods in X. The single global dump can now be illegal. Enumerate independent partitions of X, with at most Bell(k) choices. Fix one with l blocks. In an optimum there need be only one nonsingleton pure-I block. If several occur, keep a pure block containing a least b among pure blocks. In each other pure block keep an a-minimizer as a singleton and move the rest to the chosen block. Its b stays fixed, its a cannot rise and the singleton b cannot fall. The transformed solution is no worse. Allow a special pure block of any positive size or none.

Initialize cover blocks at bare scores. Scan I by nondecreasing b. Each vertex can stand alone, enter the special pure block, or join any cover block disjoint from its neighbors. Because I is independent, eligibility for the latter never changes. For each cover block keep three states (untouched, touched without nominated outsider, touched with nominee). The first outsider changes the b term by q min(0,b_i−B). Later ones cannot change it. Optionally nominate one outsider and pay the improvement q(A−a_i) once. For the special block use absent, opened with nomination owed, complete. Its first vertex pays q b_i−p, and one mandatory nomination on opening or later contributes −q a_i. Reject an outstanding debt at the end. A singleton pays its actual score. No membership is skipped.

For a fixed assignment, maximizing over nominations recovers every separate a minimum. Premature nomination can only underestimate. All continuations depend on the flags and fixed cover blocks alone, since the b contribution has already been paid. Induction proves the maximum is exact and backtracking gives a partition. This yields FPT by vertex cover even with arbitrarily many distinct coordinates and conflict endpoints. With adjacency sets, intersections over all blocks scan O(k+1) vertices per outsider. A conservative time bound given X is

    O(n log(n+1)+e+Bell(k)·(k²+1+n(k+1)3^(k+1))).

Space O(n+e+k²+n3^(k+1)) words including persistent traces, processing partitions sequentially. Sorting edges and the optional greedy cover heuristic add O(e log(e+1)+(k0+1)²(e+1)) time for k0 endpoints of a maximal matching (k0≤2 times optimum), accounting for Python set differences. Sorting the trimmed cover can be included here. For k=0 the original linear star is simpler. Matching conflicts can make k large, and disconnected components cannot generally be optimized separately since nonadjacent vertices across components may share a block. Even a star has unbounded endpoint count. No treewidth bound is inferred.

## Iteration, integer costs and controls

A threshold witness of numerator v and count l gives the next threshold v/l. At zero residual stop. After a possible initial downward move, positive residual moves strictly increase the threshold. A new positive active line must have smaller block count than the previous line, by comparing at both thresholds. Thus ≤n+2 solves suffice per fixed graph and direction. The endpoint interval code starts with no cuts, adds one violated edge until feasible and reuses preparation within a round. A feasible relaxed maximum is exact. Multiply threshold bounds by at most 2(e+1)(n+2) and add O(n+e log(e+1)) per violation scan, using maximum r along the way. The benchmark cover and CP variants directly use all edges with no cut rounds. An empty conflict relaxation uses the F03-R linear oracle. Sign-only verification needs q=1,p=0 in each orientation. For h requests exact replay needs at most h+1 interval evaluations plus policy costs. No polynomial bound in the unrestricted graph size follows.

With input magnitudes ≤2^L including initial p,q,D, iterated numerators have L+O(log(n+1)) bits and denominators O(log(n+1)). Coordinates, products, dummy penalties, DP sums and comparisons fit O(L+log(n+1)) bits up to constant factors. With b bits, charge O(b) per add/compare and O(M(b)) per multiplication (schoolbook O(b²)), plus exact fraction reduction, conservatively O(b²) with classical gcd. Masks and addresses may require O(r+log(n+1)) bits (O(k log(k+2)+log(n+1)) suffices for cover). Word counts assume these widths and constant amortized dictionary access. CP-SAT is separately limited by integer model ranges. It gives each block an earliest-a leader, assigns every vertex once and bounds a leader's b by each assigned b. Positive q forces its maximum feasible value. Only OPTIMAL is accepted. No floating solver objective certifies a bound.

For the policy oracle with M pairs, list the Bell(n) worlds only at n≤6. A pure strict sign cell contributes its size. At depth zero any other cell contributes zero. At positive depth maximize the sum of the two child values over available nontrivial splits. This proves optimal strict mass by induction for uniform worlds and truthful future answers. Depth one gives the immediate rule. Complexity is exponential, e.g. O((h+1)4^M M Bell(n)) elementary bit operations allowing retired tests, plus enumeration. This oracle never reads empirical truth for choosing a pair.

## Independent star check

For a star with at least one edge and optional isolated vertices, separate the hub block from its nonempty complement J. Guess β=min b on J, bounded by the smallest neighbor b. Every other vertex earlier than β must join the hub. Beyond these forced vertices keep at most one optional nonneighbor as an a witness. Moving any remaining hub companions to the earliest block of J cannot lower the objective. Enumerate β and the optional vertex. The complement is free. Its exact threshold score by the F03-R linear formula is

    q min_J b − p + Σ_J g_i − min_J(q a_i + g_i).

When the global b-minimizer in J has positive gain, its adjusted cost q a+g=q min b−p is itself minimal, so the formula includes that case too. Two smallest entries for each minimum per β suffice to remove one vertex in constant time. This gives O(n²) time, O(n) space and an independent check on the faster fixed-cover scan. The initial audit implementation missed the complement's −p, producing an immediate disagreement. Restoring that term resolved the discrepancy. The all-zero two-vertex regression at p=2, q=3 must yield −4. A further 200 random stars compare the audited formula to the cover DP.
