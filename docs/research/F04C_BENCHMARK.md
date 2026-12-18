# Matched performance and exactness

**The graph structure matters more than the number of retained columns in several regimes.** The strongest large-star result comes from avoiding the endpoint parameter. On actual ABB query sessions even the faster implicit selector has little advantage over a sorted prefix.

## Design and controls

See [raw main](../../results/F04_C/bench.csv) and [summary](../../results/F04_C/bench_summary.csv), [additional comparison](../../results/F04_C/extra/bench_summary.csv) and [assignment alone](../../results/F04_C/assignment/bench_summary.csv). Timings use Linux, CPython 3.12.14, four CPU equivalents, shuffled method order, one thread in CP-SAT. Other jobs including test collection ran concurrently. No frequency isolation. Times are descriptive. A synthetic cell has 11 distinct seeded instances, hence its nearest-rank p95 is its maximum. There is no repetition-based uncertainty estimate for a single input.

Synthetic coordinates are integer stress inputs, not claims of realizable schedules. Both individual minima belong to the endpoints. The ABB sample takes the first 15 eligible cycles per system in archive order with 6–40 failures, unresolved free sign and at least three simulated two-bin cross pairs. Threshold and interval use the first three such DIFFERENT edges. Sessions start fresh and run leverage up to three answers, with verified identical requested pairs and exact intervals. D comes from the full archived record. No query acquisition time is included. These are archived workloads, not a new held-out cohort.

Measure a fixed threshold 1/3 in coordinate units, both normalized interval endpoints with Dinkelbach iteration, and ABB sessions separately. Compare exact outputs within each cell/case/task. Witness partitions can differ. Endpoint intervals use lazy cuts, cover and integer-program intervals use the full graph. Original F04-B uses its own heap and transitions. The heap, sort, all, Hungarian and ordered matrix variants share the new anchored DP. Additional runs compare the implicit sweep with four same-input controls. Paired ratios divide times **within a run** then take the median. The main comparison preceded addition of the sweep option.

## Results

Main threshold latency in ms, median / p95. Prefix and Monge columns show median pool size in parentheses. CP-SAT reports exact count out of 11 or 30 for ABB. A dash indicates an unscheduled cell.

| Input n,r | F04-B | Untrimmed | Heap prefix | Ordered Monge | Cover | CP-SAT |
|---|---:|---:|---:|---:|---:|---:|
| Path 8,7 | .568/.854 | .248/.428 | .266/.489 (1) | .271/.403 (1) | .393/.727 | 11 |
| Path 24,7 | .740/1.483 | 1.277/1.848 | .864/1.779 (10) | .726/1.174 (7) | 2.823/6.78 | 11 |
| Path 160,7 | 1.339/2.335 | 9.287/13.212 | 1.249/1.656 (10) | 1.118/1.844 (7) | 19.668/21.928 | — |
| Path 1000,4 | 1.444/1.527 | 5.344/6.041 | 1.695/1.951 (6) | 1.983/2.098 (4) | 20.768/38.456 | — |
| Path 1000,7 | 3.297/4.041 | 60.959/64.051 | 3.097/5.659 (11) | 3.276/4.073 (7) | 147.816/186.100 | — |
| Star 32,9 | 10.191/21.274 | 9.588/14.135 | 6.298/8.416 (14) | 4.646/7.645 (9) | .382/.544 | 4 |
| Clique 32,9 | 1.687/2.320 | 3.248/4.929 | 2.241/3.805 (13) | 1.685/2.387 (9) | — | 2 |
| Matching 32,8 | 2.220/3.860 | 4.752/10.693 | 3.143/3.422 (14) | 1.958/10.931 (8) | 20.378/21.690 | 5 |
| ABB | .208/.437 | .225/.645 | .145/.309 (5) | .146/.381 (5) | .240/.621 | 28 |

For r=7 untrimmed beats ordered at n=8 and falls behind by n=24. The dense ordered selector itself loses to the same-DP heap prefix at n=1000. It saves DP work but spends time selecting. At that cell Hungarian takes 7.197 ms. The implicit sweep changes the balance.

| Additional run, sweep | Median / p95 ms | F04-B / sweep | Monge / sweep | Sort / sweep |
|---|---:|---:|---:|---:|
| Path 1000,7 threshold | 1.892 / 3.227 | 1.703 | 1.711 | 1.693 |
| Path 1000,7 full interval | 22.863 / 33.877 | 1.348 | 1.468 | 1.509 |
| Path 8,7 full interval | .471 / .917 | 1.522 | 1.034 | .976 |
| ABB threshold | .140 / .218 | 1.265 | .932 | 1.016 |
| ABB interval | .278 / .550 | 1.212 | 1.046 | 1.010 |
| ABB complete session | 1.531 / 2.451 | 1.052 | 1.016 | .992 |

At path 1000,7 median phase times in µs (preparation, gains and matrix, selection, DP, reconstruction including witness score) are 265 / 1153 / 698 / 540 / 382 for ordered and 250 / 187 / 383 / 538 / 371 for sweep. Sweep selection includes building the small retained matrix. Component medians need not sum to the median of totals. The isolated assignment control starts with sorted coordinates and offsets. At m=1000,r=64, dense Hungarian, matrix and sweep medians are 172.73, 12.64 and .409 ms. The paired matrix/sweep ratio is 31.51. At m=100000,r=7 it is 3.49. These gains do not measure complete optimization.

**Stars.** On 32,9 the median paired ordered/cover threshold ratio is 14.05. At 256,24 the cover method finishes all eleven thresholds (2.299 / 3.667 ms) and intervals (22.685 / 38.312 ms). The comparator with a ten-cut limit for thresholds and ten-vertex F04-B interval cap resolves four thresholds and no intervals. This is a cap comparison, not a timeout or a speed ratio against uncapped endpoints. A [separate quadratic star calculation](F04C_ALGORITHMS.md) verifies all 22 star thresholds and 44 returned endpoints. Cover is expensive even on a path with four cover vertices. No one implementation dominates.

## Completeness and memory

Of 2414 main timings 2306 are exact. CP-SAT completed 134/222, with a one-second search limit per call, one worker, including 28/30 ABB thresholds, 19/30 intervals and 20/30 sessions. Even the completed ABB CP sessions have median 64.784 ms. The model is compact but does not exploit special structure. CP was scheduled only for n≤40. Cover was scheduled for heuristic covers ≤4 and missed two path-1000-7 intervals at the three-second task cap. The 18 remaining censored rows are the large-star cap cases. Alarm delivery can lag inside native calls. Timings of censored cases remain in raw data and are excluded from quantiles. The extra run had 1550/1550 exact, isolated assignment 154/154. Hungarian omitted when m r² exceeded five million in the latter. No unexplained matched-output disagreement.

Separate tracemalloc calls measure Python allocation peaks on successful thresholds, ABB tasks and the first synthetic interval per cell. Isolated assignment memory uses its first case. At path 1000,7 maximum observed threshold bytes are 132056 for B, 467536 for heap, 466392 for matrix and 176896 for sweep. At star 32,9 cover takes 12520 vs 173932 for matrix. These exclude native solver allocations. Process high-water RSS was 107904 KiB for the main sweep of methods and 88940 KiB for the additional run, including imports and output accumulation. No per-solver native-memory advantage is inferred.

The [exact suite](../../results/F04_C/exact.txt) covers all 1099 labelled graphs through five vertices (12347 feasible partitions for the graph fixtures), 240 seeded cases up to seven vertices including 100-digit scales, 600 matrices with 6544 nonempty subsets (4778 feasible), 1000 extra sweep comparisons, independent budget trees, timings with zero costs, contradiction checks and witness scoring. CP-SAT is used on the small graph fixtures and ordinary-scale random cases. Extreme integers are tested outside CP-SAT. These finite checks complement the proofs.
