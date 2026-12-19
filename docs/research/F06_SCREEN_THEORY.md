# Gate 3 • A sufficient sign test before questions

Let F be the nonempty failure set and D a positive normalizer. At budget zero the feasible worlds are **all** partitions of F. Every block is nonempty. For a partition P, the paired difference is

$$
\Delta(P)=\frac{1}{D|P|}\sum_{S\in P}
\left(\min_{i\in S}b_i-\min_{i\in S}a_i\right).
$$

The test uses only the failure coordinates, which already account for intervening passes. It takes linear time in their number. It returns A, B, a proved tie, or defer.

## Lemma and proof

Assume $a_i\le b_i$ for all i. In a block S, take a minimizer j of b. Then $\min_S a\le a_j\le b_j=\min_S b$. Each summand is nonnegative, so B cannot win. Under this assumption A wins strictly under **every** partition if and only if $\min_F a<\min_F b$.

For sufficiency, take any partition and let S contain an index attaining the global minimum of a. Its contribution is at least $\min_F b-\min_F a>0$. All others are nonnegative. Dividing by the positive denominator preserves strictness. For necessity, the single-block partition is feasible at budget zero and its numerator is exactly that difference. If the minima coincide it gives a tie. Swapping a and b proves the symmetric statement for B. In particular identical failure vectors force both endpoints to be zero. If comparable vectors differ and their minima coincide, singletons yield a strict sign while one block ties. The correct response is defer.

For example, a = (1,2) and b = (1,3) can arise with one pass. A weakly dominates and improves at the second failure. Both minima are 1, so the single block refutes strict victory. For **incomparable** vectors the test makes no claim, even if the true interval has a strict sign. A DIFFERENT edge can eliminate the single-block world, so the necessity argument is restricted to the empty transcript.

## What was checked

The finite check enumerates every pair of vectors on {0,1,2} for lengths 1 through 5 (66,429 pairs), and every pair of permutations of ranks 1 through m (15,017 pairs). The two domains overlap and are reported separately. For each input the test enumerates all set partitions, compares exact endpoints with D and checks the lemma in both directions on comparable inputs. The proof above covers unrestricted coordinates.

[Screen decisions](../../results/F06/screen_cases.csv) and [screen coverage](../../results/F06/screen.csv) include the empty-transcript D result for each locked cell. Exact decisions include proved ties. A zero denominator gives NA. The [fallback table](../../results/F06/fallback.csv) describes what D decides among deferred cases. D also runs on every screen hit to verify the sign and recover exact bounds. No timing comparison or uniqueness claim follows from these counts.

## Readback at the median or sole stored timing

The screen made zero contradictory claims in 987 budget-zero checks across 47 cells. These are software checks on reused inputs. The following ratios refer only to the specified panel and timing.

| Panel | Config | Hits / exact decisions | Hits / cases |
|---|---|---:|---:|
| F05 historical | base | 26/30 | 26/41 |
| F05 historical | M | 13/19 | 13/41 |
| F05 historical | S | 13/14 | 13/41 |
| F05 historical | T | 12/20 | 12/41 |
| F05 historical | O | 27/31 | 27/41 |
| F04-D held historical | D0 | 7/13 | 7/22 |
| F04-C transplants | C0 | 19/25 | 19/141 |
| F04-D Closure | C0 | undefined (0/0) | 0/3 |

For the two primary F05 sensitivity contrasts the same 13/41 coverage corresponds to different fractions of all exact decisions. Coverage among exact decisions alone can overstate the fraction of a panel settled by this lemma.

| F05 historical | Deferred | D wins among deferred | D ties | Still unresolved |
|---|---:|---:|---:|---:|
| base | 15 | 4 | 0 | 11 |
| M | 28 | 6 | 0 | 22 |
| S | 28 | 1 | 0 | 27 |
| T | 29 | 8 | 0 | 21 |
| O | 14 | 4 | 0 | 10 |
