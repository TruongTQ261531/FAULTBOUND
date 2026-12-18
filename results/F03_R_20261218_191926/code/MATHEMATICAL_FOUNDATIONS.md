# FAULTBOUND V4 mathematical foundations

## Estimand

Use the same complete suite, fixed outcomes and fixed serial costs under the two orders. Let `F` be the failing execution units in the common suite. Each admissible partition of `F` represents one assignment under an equal-severity, single-fault-per-failure model. One latent fault is represented by each block. Faults with no observed detector and overlapping assignments are outside this model.

For A minus B, rank coordinates are one-based integers. The paired APFD difference is the mean of the blockwise minimum B rank minus minimum A rank, divided by the common suite size. The common APFD constant cancels. For APFDc use the serial midpoint coordinate, twice elapsed test work before this execution plus its own duration, then divide the same paired difference by twice the common total duration. Nonnegative costs ensure the earliest scheduled detector attains a minimum midpoint, including zero-duration ties. Zero failures give no metric. Zero total cost gives no APFDc.

## Proof of the V4 bound

Fix k and write t=k−1, d_i=B_i−A_i. Fix an index j globally minimizing B. Take the block containing j. In every other block retain an A-minimizing index and move the remaining members to j's block. The sum of contributions is nondecreasing, with k unchanged. Other blocks retain their A minimum and can only increase their B minimum. The central block retains its B minimum and can only decrease its A minimum.

Every remaining candidate is now described by t singleton indices S outside j. Its numerator is
`B[j] + sum(d_i for i in S) − min(A_i for i outside S)`.

Let P be the set of t largest deltas excluding j, with stable tie handling. Let q be any A-minimizer outside S in a candidate solution. If q is outside P, the best possible sum of t deltas is attained by P, and q stays outside P. The value at P is therefore at least the candidate value.

If q is in P, S excludes q. Its sum is at most the prefix sum minus d_q plus d_next, where next is the largest delta outside P and j. Subtracting A_q gives the prefix sum plus d_next minus B_q. Maximize this upper bound over q in P by choosing one of minimum B_q. The partition formed by replacing that q with next has q in the residual block, so its actual value is at least this branch bound. Both branch bounds upper-bound their cases and are achievable as a maximum of the two, since the unmodified prefix attains the first branch and the swapped configuration cannot exceed the overall upper bound. The second branch is skipped for empty P or when next does not exist.

Sorting deltas once and scanning prefix sums, prefix B-minimizers and suffix A-minima computes all k. Swapping A and B gives the lower curve. Store one optional swap and the prefix size per k. A witness is expanded in O(m) time using membership in the stored prefix, with at most one swap. Explicitly materializing all witnesses requires Ω(m²) output, while all values plus compact witness descriptors use O(m) space and O(m log m) arithmetic operations and comparisons. Exact rational bit cost depends on the coordinates and denominators.

## Why published endpoint scores are insufficient

Take n=8 tests and m=4 failures. Let A=(1,2,3,5). Compare B=(2,4,3,5) and B′=(2,4,5,3), with indices aligned by failing unit. Both pairs have the same APFD inputs at FFMap-S and FFMap-U, including the same four per-method endpoint scores and positive paired deltas +1/8 and +3/32. The exact paired intervals are [1/24,3/16] for A vs B and [−1/16,5/24] for A vs B′. Preserving only the endpoints loses the matching between failing units in the two rankings. The example remains valid for APFDc with unit durations.

## Scientific bounds

If the coordinate vectors have the same multiset, every fixed-k interval contains zero. For a uniform partition with k blocks, permuting failure IDs preserves the partition law. The expected mean of the block minima is therefore identical for the two coordinate vectors, so the mean paired difference is zero. An APFD suite consisting entirely of failing executions has this property for any two orders. This makes strict dominance untestable on the all-detector APFD projection even when the number of reported faults is supplied.

Weak dominance means L≥0. Strict dominance means L>0. A possible reversal relative to positive endpoints requires L<0, with the symmetric criterion for negative endpoints. An interval represents extreme attainable values. It need not contain an attainable value at every interior point. Pairwise witnesses generally differ by pair. Sign uncertainty from mapping and sampling variability from runs are separate.

A weighted mean has sharp aggregate extrema obtained by averaging per-run extrema only when the admissible mappings form a Cartesian product over runs and the weights are fixed and nonnegative. Repeated tests across builds can invalidate that as a model of actual causal mappings. A global ranking over several techniques requires simultaneous consistency.

If trusted evidence establishes only must-link groups, contract the connected components of these equal-fault links before scanning. Each component receives its independent minimum A and B coordinates. A partition of components corresponds bijectively to an admissible partition of the original units, and minima and the fault count are preserved. Use the original suite size and original total test work for normalization. This is an exact conditional extension. Mixed cannot-link constraints and invalid causal links require a separate analysis. No must-links were inferred from ABB data.
