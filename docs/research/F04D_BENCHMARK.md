# Exact solver comparisons

The practical alternative is often the older solver. F04-D is useful for many conflict endpoints but few distinct neighborhoods. F04-C cover finished the entire primary grid. On small timed sessions a linear free step plus lazy negative edges is typically cheaper.

## Design

The [driver](../../src/f04d/benchmark.py) generates nine independently seeded pairs of complete schedules for each of 14 synthetic configurations. Path has 2k edges on 2k+1 vertices plus isolates. Dense is complete bipartite between k vertices and the remainder. Private gives each outside vertex one neighbor cyclically. Random seeds a matching then adds cross edges with probability .45. Each has a size-k cover and k disjoint matching edges. The actual pruned greedy cover used by code can be larger. The family name gives failure count n, designed k, suite multiplier and cost distribution. Failure share is the reciprocal multiplier, including 100%. Unit costs or powers of two with exponent uniform on 0…12 are fixed across both permutations. Input order and randomized algorithm order use seed 40404.

The separate timed sample is the first 18 eligible F04-C transplants in stored order with 5–10 failures. It is a runtime sample only. A subsequent [supplement](../../results/F04_D/supplement) adds every eligible primary held-out history, repeats timed and five small synthetic configurations, and includes an ODP baseline. Its results stand separately. The held-out density is recoverable as failures/tests in coverage.csv. In timed static tasks we use the first three lexicographic cross-label edges or all if fewer. Sessions start unconstrained, recompute both exact bounds and choose identical leverage pairs up to three answers or a decision. All strict and tied cases enter. Runtime excludes data collection and waiting for replies.

Three tasks measure optimization at p=1,q=3 in coordinate units with partition, full normalized interval with both partitions, and complete evidence session with interval path. All methods reconstruct witnesses. Every completed static partition is checked for membership, edges and exact score. Successful methods must agree on the integer optimum, rational endpoints or whole session path. Tie partitions need not match. Sessions compute witnesses internally, only decisions, endpoints and pair choices are compared. No timeout incumbent or relaxed output counts. Independent [correctness checks](../../tests/f04d) include all small graphs, big integers and CP-SAT. A single successful program in a cell alone cannot cross-validate it.

* B and untrimmed use the archived F04-B kernel. Monge and sweep are the F04-C ordered matrix and implicit marginal algorithms. Interval and session variants add one violated edge at a time with exact convergence. Static threshold tasks include every edge directly.
* Cover uses the F04-C cover partition scan. Types and frontier are the [two F04-D anchor choices](F04D_THEORY.md). These and the generic solvers operate directly on all constraints. Times charge selection of the greedy cover and the extra safety check for promoted size.
* CP uses the F04-C minimum-leader OR-Tools CP-SAT formulation with one worker. Partition uses canonical first-bit submask DP over all failures. Supplementary ODP adapts [Rahwan's published implementation](F04D_EQUIVALENCE_AUDIT.md) in Python using exact signed integers, forbidden blocks and predecessor masks. Both full-set solvers share the independent-mask precomputation.
* For ODP keep two distinguished vertices. End with their common block or enumerate the split between their two blocks. Other blocks are peeled in decreasing order of smallest ID. At residual mask M of ordinary vertices the next peeled minimum must be smaller than every already peeled ID. Every partition admits this order, and membership outside M determines the bound. An impossible residual gets no finite score. This proves the restriction and supports exact witness reconstruction even with negative weights. Total work is O*(3^n) with smaller enumeration constants than basic partitioning. This is a reimplementation of the split rule, without the original Java runtime or IP hybrid.

## Accounting

Linux, CPython 3.12.14. One wall-time observation per case and method with a 1.2 s alarm, CP limit 0.35 s per solve, potentially delayed while in native code. A separate tracing call on the first success per family/task/method had a 4 s alarm. Peak means Python allocations traced in that call. It excludes native CP memory. Process high-water RSS across all methods was 96,740 KiB primary and 114,660 KiB supplementary. Peak fields have one observation per cell, hence no memory distribution claim. Median and nearest-rank P95 times use successful runs only. In nine-case cells P95 is the maximum. Host noise, interpreter overhead and the small number of replicates preclude fine speed rankings.

Resource guards skip full-set methods above n=12, CP above 32, endpoint solvers above 11 active core vertices, cover above 5 cover vertices, and F04-D above 11 promoted-plus-cover vertices. These are implementation limits. In lazy intervals a guard may trip after work on earlier rounds. The primary 2,754 calls had 1,722 exact, 51 timeout and 981 guard exits (653 endpoints, 306 n, 22 anchors). The supplement had 2,197 exact, 3 timeouts and 80 guard exits out of 2,280. No unexplained disagreement. Primary coverage combines tasks solely for accounting.

| Primary method | Exact / 306 | Timeouts | Guard exits |
|---|---:|---:|---:|
| untrimmed | 134 | 20 | 152 |
| B | 134 | 15 | 157 |
| Monge | 134 | 0 | 172 |
| sweep | 134 | 0 | 172 |
| cover | 306 | 0 | 0 |
| types | 288 | 0 | 18 |
| frontier | 301 | 1 | 4 |
| CP | 147 | 15 | 144 |
| partition | 144 | 0 | 162 |

## Regimes

Times below are milliseconds. Ratios are medians of paired cover/frontier times within successful intersections. The last row is censored and cannot support an overall speed claim.

| Synthetic family | Frontier threshold median | Frontier interval median / P95 | Cover interval median | Paired interval ratio | Frontier intervals |
|---|---:|---:|---:|---:|---:|
| path 10/3/6 skew | .248 | 2.497 / 4.505 | 14.653 | 5.85 | 9/9 |
| dense 32/1/4 skew | .151 | 1.161 / 1.239 | 1.034 | .98 | 9/9 |
| dense 64/2/4 skew | .312 | 2.886 / 3.322 | 4.170 | 1.40 | 9/9 |
| dense 64/3/4 skew | .425 | 4.000 / 4.764 | 8.701 | 2.17 | 9/9 |
| dense 64/4/4 skew | .628 | 5.747 / 6.914 | 23.082 | 3.93 | 9/9 |
| dense 256/3/4 skew | 1.554 | 18.979 / 21.962 | 45.654 | 2.35 | 9/9 |
| private 256/3/4 skew | 1.558 | 20.824 / 23.437 | 533.419 | 25.20 | 9/9 |
| private 64/4/4 skew | 6.476 | 74.564 / 85.464 | 540.213 | 7.26 | 9/9 |
| random 64/4/4 skew | 9.845 | 395.191 / 988.972 | 442.372 | 1.37 | 5/9 |

On private 256, the median frontier threshold had h=6 and 18 retained columns. Median kernel phases were 275 μs preprocessing, 106 μs selection, 629 μs DP and 123 μs reconstruction/checking. Traced interval peak was 46,772 bytes. Phase medians exclude the outer guard and cover selection and need not sum to the wall median. At dense 256 with the same multiplier the corresponding h and column count were both 4 and median DP time fell to 22 μs. On random 64 the types variant never passed the anchor guard. On private 64 its full intervals were faster than frontier (68.31 vs 74.56 ms). On path 10/3/6 the sweep's lazy interval took .615 ms. In the supplement ODP on dense 12 needed 64.26 ms per interval and improved on canonical partition by 2.39× paired. Small k alone does not choose a winner.

## Timed workloads

All primary timed methods completed 18/18 in each task. The last two columns are supplementary complete sessions from distinct held-out strata. Each cell there gives median / P95 ms, with exact count in parentheses when censored.

| Method | Timed threshold | Timed interval | Timed session median / P95 | Historical n=22 | Reconstructed n=6 |
|---|---:|---:|---:|---:|---:|
| untrimmed | .113 | .243 | .560 / 1.299 | .066 / 1.381 | 1.051 / 2.783 |
| B | .110 | .273 | .587 / .979 | .068 / 1.444 | .879 / 3.018 |
| Monge | .099 | .257 | .617 / .997 | .058 / 1.356 | .883 / 2.520 |
| sweep | .109 | .233 | .620 / 1.102 | .064 / 1.355 | .940 / 2.541 |
| cover | .070 | .384 | 1.505 / 4.981 | .225 / 3.118 | 2.910 / 6.992 |
| types | .081 | .366 | 1.342 / 12.445 | .238 / 2.261 | 2.180 / 4.478 |
| frontier | .071 | .310 | 1.133 / 1.959 | .196 / 2.201 | 2.553 / 4.231 |
| partition | .239 | .853 | 4.127 / 37.568 | .086 / 38.791 (19) | .429 / 450.811 (3) |
| CP | 2.242 | 13.754 | 45.949 / 93.770 | 11.284 / 279.144 | 52.192 / 208.354 (4) |
| ODP, supplement only | — | — | — | .109 / 16.941 (19) | .426 / 177.353 (3) |

These results support a practical starting point of free or lazy endpoint verification on short transcripts and a switch to structural algorithms when endpoints grow. No adaptive dispatcher was trained or evaluated. In particular the 25× effect belongs to a controlled synthetic family. [Raw rows](../../results/F04_D/benchmark.csv) · [all cells](../../results/F04_D/bench_summary.csv) · [supplement](../../results/F04_D/supplement/bench_summary.csv).
