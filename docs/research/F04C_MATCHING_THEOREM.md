# One pool for all row deletions, at one threshold

## Setting

Use the [F04-B model](F04B_THEORY.md) unchanged. Contract SAME classes by separate minima, project DIFFERENT edges and reject loops. A partition of contracted vertices into independent sets lifts uniquely to the original classes. For a block S write A(S)=min a, B(S)=min b. Maximize

    H = sum over S of [q(B(S)−A(S))−p],    q > 0.

Here p/q is in coordinate units. D is fixed by the original suite including passes. Positive H means that some normalized difference exceeds p/(qD). Swapping schedules gives the other direction.

## Row-deletion property

Let C be any finite rectangular matrix with fixed forbidden edges allowed. Costs can have either sign. Add r distinct dummy columns accessible to all r rows. For |C| bounded entrywise by W on real edges use M=2rW+1 on every dummy edge. This prioritizes real cardinality since the difference of any two real subtotals is at most 2rW. Encoding forbidden edges by M+1 works here because a solution using such an edge can switch to a free dummy. Use exact scaled integers.

Take **any** minimum-cost full matching F saturating the rows. Keep just its real columns R. For **every** subset T with a real injection, the minimum real cost on T is unchanged on restriction to R. In particular infeasibility cannot be created on such T. There are at most min(r,m) retained columns out of m real columns. On a complete matrix with m≥r, r is necessary if the full row set must also be preserved.

**Proof.** Take an optimal real injection P for T minimizing use outside R. Suppose a P-only column x exists. Follow its P edge to a row, that row's F edge to a column, and continue along P if possible. Cancel common edges first. Every visited row is in T and has both edges. The degree-one start and maximum degree two force a simple path ending at an F-only column y. In F, replacing its path by the P edges saturates exactly the same rows. If y is dummy this strictly improves real cardinality, impossible. Otherwise exchanging in either direction is feasible, including in P. If the two subtotals differed, the more expensive matching could improve. Hence they tie, and exchanging in P removes x in favor of y in R, a contradiction. Empty T is trivial. This proves value preservation, not preservation of every optimizer, nor that simply restricting F to T works. For rows [0,1] and [0,9], the first row alone wants the second row's assigned column.

The result is standard assignment exchange in disguise. See [equivalence audit](F04C_EQUIVALENCE_AUDIT.md) for a second derivation. Random trials motivated the question and supply no premise of the proof.

## Why this particular cost suffices

Let the core consist of all conflict endpoints and a chosen global b-minimizer j0. All outsiders are isolated. For i outside, let g_i=max(0,q(b_i−a_i)−p). Include every g_i in a common baseline. A core block S earns q(B−A)−p. Assigning outsider i to this block instead of taking its baseline changes value by

    q max(0,A−a_i) − q max(0,B−b_i) − g_i.

When this is positive, a_i<A. Choose as row j the first vertex of S sorted by (b,ID). These rows are distinct even for equal b. For profitable assignments the increment equals

    q A − C[j,i],   C[j,i] = q a_i + g_i + q max(0,b_j−b_i).

Indeed the positive parts of the exact and affine increments coincide everywhere. For a fixed partition and fixed subset T of assigned rows, the affine row constants sum independently of the injection. Minimize C on T. Maximizing over T including the empty set gives exactly the optional optimum. Nonpositive affine terms can be dropped, freeing columns, so post-exchange profitability never needs to be encoded as a forbidden edge. Fixed row-specific eligibility works in the generic lemma. Block-specific eligibility changing with the partition need not work. With one row and costs [0,1], later forbidding the first edge destroys preservation. Arbitrary masks also break ordered assignment.

**Two bounds for the complete objective.** Start with an optimal full partition. In every core block retain at most one outside a-minimizer if the core alone does not attain that minimum. In a pure outside block keep one a-minimizer as a singleton. Removing other outsiders cannot lower b minima and preserves the chosen a minima. Release all extras at their nonnegative baseline, including replacing a negative singleton by zero. No a-minimizer of the block containing j0 was lost, and its b minimum stays fixed. These abstract choices give at least the starting score. Drop unprofitable assignments. Apply the row-deletion property to their actual rows, drop any nonpositive terms again. Conversely, realize any such reduced solution by expanding core blocks with designated outsiders, taking unused positive gains as singletons, and placing every remaining outsider with j0. This last step cannot decrease the score. Together the inequalities force equality of the maxima and exact witness attainment. Retention affects only eligibility for assignment, never the baseline, denominator or membership in the reconstructed partition.

## How far can a pool travel?

Adding an unchanged-cost row to an assignment can be handled by a single shortest augmenting path from it in the residual network. Differences with an optimum consist of one augmenting component and exchanges on old rows, none improving the old solution. Include enough dummies with a common bound in advance. For deletions recompute on the retained columns. Newly introduced conflicts, schedule reversal, SAME and threshold updates can change costs or eligibility. Reuse the sorted order, adjacency masks and allowed blocks within an orientation and cut set. Reusing the optimal columns on a changed matrix without a new certificate is unsafe.

Even one row with B=0 gives C=max(a_i,b_i−p) at q=1. With A=6 and outsiders (0,4),(1,1), p=0 uniquely selects the second and p=4 uniquely selects the first. Both are profitable at their respective thresholds. For arbitrary m take (i,2m−i) for 0≤i<m, A>2m. At p=2m−2i the unique minimizer is i. Hence no threshold-independent real pool bounded only by r preserves all optimal assignments on general integer inputs. These coordinates are algebraic examples, with no claim about a specific schedule generator or the set of thresholds visited in one run. The simplest change-of-winner example needs at least two contenders. See [regressions](../../tests/f04c/test_exact.py).
