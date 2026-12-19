# F04-E | Verification, comparative runtime and decision value

![Separate panels for historical decisions and synthetic runtime](../../results/F04_E/evidence.svg)

**Two different effects.** Checking all compatible mappings can withhold a misleading claim. Changing exact algorithms cannot change the answer to the same mathematical question. The synthetic timing comparison on the right has no bearing on the number of misleading historical claims on the left.

## Historical readback

[Independent readback](../../src/f04e/histories.py) builds midpoint coordinates from stored call times, recreates the two orderings and computes reference labels from disjoint reversion failures. It independently projects the original diagnostic replies onto SAME components and DIFFERENT edges. For each of 28 cases, three timing settings and four budgets, it compares exact rational bounds and validates witnesses from B, C-cover, D, E direct and E with automatic fallback against the archived transcript. This gives 336 comparisons per method, including repeated states after stopping. All matched. Of 1,897 threshold calls in the automatic runs, 409 used D. This is a software replication on existing data.

| Fixed timing panel | Cases | Strict agreement of extremes | Wrong under intervention | Strict at 0 / 1 / 2 / 3 |
|---|---:|---:|---:|---:|
| Historical, joint median | 22 | 19 | 4 | 13 / 15 / 15 / 15 |
| Historical, timing 1 | 22 | 17 | 2 | 12 / 15 / 17 / 17 |
| Historical, timing 2 | 22 | 18 | 2 | 12 / 14 / 14 / 15 |
| Reconstructed, joint median | 6 | 4 | 0 | 1 / 1 / 2 / 3 |
| Reconstructed, timing 1 | 6 | 4 | 0 | 1 / 1 / 2 / 3 |
| Reconstructed, timing 2 | 6 | 4 | 0 | 1 / 1 / 1 / 2 |

The schedules are increasing repaired median duration with lexical ties versus the archived fixed hash order. APFDc uses joint execution costs including passes. Each replicate uses its own fixed and joint times. Later regression tests run on earlier production code. [Source freeze and selection](F04D_DATA_VALIDATION.md) · [raw audit](../../results/F04_E/histories.csv).

Among 19 agreements, free verification withheld six. The four wrong ones were click.7, jinja.0, sqlparse.0 and marshmallow.2. All four remained undecided after three truthful requests. The other two were correct, click.6 and python-semver.3. A SAME reply on each restored the correct certification. This explains the entire +2/22 gain. One patch pair concerns functionality changes. The other three of 22 had no strict agreement. The 10-pair [distinct-issue subset](F04D_INTENT.md) contains one misleading agreement, jinja.0, with eight strict free and nine by three. The denominator 10 counts corroborated pairs, irrespective of agreement.

The historical number certified at three is unchanged versus SAME-only and the B cap on the same replies. The exact mixed interval is narrower on average than SAME-only by .0193. The original case-weighted project bootstrap for the change versus free is +9.09 percentage points with descriptive range [0,26.67]. Five projects, 36 patches, repeated observations and selected repairs limit inference. The known-mapping minimum certificate counts are 13/3/1/2/3 at sizes 0/1/2/3/>3. An oracle knowing whom to ask could reach 19. The unchanged leverage policy reaches 15. See [D's robustness and evidence analysis](F04D_PRACTICAL_UTILITY.md), including 13 incorrect strict claims in 440 noisy trials. No fresh diagnosis, deployment saving or policy effect is inferred.

## Independent correctness checks

The [uploaded program](../../reference/F04E/check_f04d_partition.py) reproduced [1,099 graphs and 6,594 comparisons](../../results/F04_E/inherited.json). We evaluated the same inputs with reconstruction in four settings. Of these reference comparisons 6,110 have outsiders, nine an empty core and 398 zero optimum. The additional [suite](../../tests/f04e) passed all ten test methods. It includes

* 142,520 graph, binary coordinate and supplied-cover combinations through four vertices, including nonminimum covers. Exact comparison uses direct partition enumeration.
* 13,008 strict and weak coloring-transfer checks, with interval equality checks at the chromatic budget.
* Hypothesis with deterministic settings, budgets of 300 random constrained schedule examples, 250 signed threshold examples and 300 order-compression examples. These test ranks, ties, passes, zero and very large costs, inversion, exact membership, signed thresholds, UNKNOWN, equalities, original-ID expansion, all pairwise line order and the zero line. Finite testing cannot replace the proof.
* 500 seeded local-table trials including trivial cases. Where the core is nonempty, all retained slot IDs, reduced losses, offsets, budget and gcd match the exhaustive marginal scan. The tests include unsafe plain deletion, uncharged overlaps, parity cancellation, malformed inputs and explicit guard behavior.
* [Source checks](../../results/F04_E/formulas.json) separately audit the printed formulas. A first explicit builder branched needlessly over independent testers. We replaced that search with testing for an available color for each after assigning the cover. No input was changed.

Two initial test fixtures required correction. The uncharged overlap example has disjoint optimum 1, initially entered as 2. The deletion test first passed four coordinates to a membership check on the three-vertex reduced universe. We restricted the reduced check to those three coordinates and verified all full restorations. Neither correction changed solver outputs. [Final log](../../results/F04_E/tests.txt).

## Main benchmark

The [driver](../../src/f04e/benchmark.py) uses seed 40405, seven trials per family, 11 families, two tasks and nine settings. Each of 77 instances has n failures and n passes including a shared leading pass. The path traverses alternating outsider and cover vertices with remaining isolates. Dense has every cross edge and private connects each outsider to one cover vertex cyclically. Family labels encode n and designed cover size. Code uses the same greedy cover routine for C, D and E unless full is specified. Within the private 16 family, variants reuse the order permutations. Cost variants include ranks, 1–5 units, many zeros, a huge common prefix, a single huge failure and a common scale of 2^120.

Each method computes a signed p=1, q=3 threshold in coordinate units and both endpoints with exact witnesses. The interval experiment uses D's shared fractional loop with all edges for every kernel, including B. Thus it isolates the kernels without B's optional lazy cuts. Output membership, conflicts and unrounded answers must agree. Method order and case order are shuffled. One Linux process times elapsed ns including checks. Resource guards apply above 11 B endpoints including the b-minimizer, cover size 5 for C, core size 11 for D/E and 24,000 bits per packed cost vector entry for E. The per-task alarm is 1.5 seconds. Trial zero successes get a separate traced call with a four-second alarm. Traces capture Python allocations only. The process high-water mark was 18,496 KiB. [Raw](../../results/F04_E/bench.csv) · [summary](../../results/F04_E/summary.csv).

| Method | Exact / 154 | Remaining cases |
|---|---:|---|
| B endpoint kernel | 42 | 112 endpoint exits |
| C cover | 154 | — |
| D frontier | 154 | — |
| E packed | 94 | 60 digit exits |
| E direct disjoint product | 154 | — |
| E uniform deletion charge | 72 | 82 digit exits |
| E all outside columns | 94 | 60 digit exits |
| E all vertices as core | 42 | 112 core exits |
| E automatic | 154 | 60 tasks used D for at least one call |

In total 960 exact, 426 resource exits, zero timeouts and zero disagreements. E packed finished 64 thresholds and 30 intervals. D had a faster median paired time in every family/task intersection where E packed finished. Automatic results include 210 fallback calls. The direct mode uses the same transformed tables with ordinary disjoint submask enumeration. All columns disables matching and whole-slot pruning together. Full disables outside reduction by using the entire vertex set as cover. Uniform replaces all λ by the largest λ. These ablations affect multiple costs, including memory.

| Full intervals, median ms over seven successes each | B | C | D | E packed | E direct | E full |
|---|---:|---:|---:|---:|---:|---:|
| path 8/2 rank | 0.785 | 1.224 | 0.686 | 1.867 | 0.963 | 10.834 |
| path 10/3 rank | 6.509 | 11.968 | 2.950 | 12.476 | 6.251 | 131.186 |
| dense 10/2 rank | 112.917 | 0.754 | 0.635 | 1.066 | 0.822 | 169.669 |
| private 16/3 rank | guarded | 13.119 | 3.702 | 37.823 | 8.426 | guarded |

## Exploratory improvements after the first benchmark

* [Order compression](../../results/F04_E/grid.csv) preserves signed comparisons. On scaled thresholds the median calculated digit requirement fell from about 2.44×10^40 bits to 103,961, still over the same 24,000-bit budget. These are estimates before allocation. The same 94 tasks completed. This is not an empirical coverage improvement.
* [Local preprocessing](../../results/F04_E/local.csv) times five alternating randomized pairs per instance at the main threshold. Local beats full in 39/77 per-instance medians. Median paired full/local ratio is 1.008. The characterization is exact but has little measured effect here.
* [Small-span scaling](../../results/F04_E/scale.csv) deliberately tests the regime missing in the main grid. A cycle with random chords and private leaves has one extra universal failure and four passes. Its supplied cover is the cycle plus the universal vertex. Adjacent exchanges after shifting the ordinary failures earlier give displacements in {−2,−1,0}. Every leaf is promoted, so h equals the number of failures. There are no donor slots here. Compare D and local E only, strict threshold zero with reconstruction, 12-second alarm per method and three paired trials per h. The E limit is raised to h=17 specifically for this experiment. This measures the bare-block algorithm, without extrapolation to large heterogeneous cost spans. All 36 calls completed and agreed. Peak process RSS reached 48,036 KiB. The historical D figure of 25.20× compares **C cover to D** on a different synthetic family.

| h | D median ms | E median ms | Median paired D/E |
|---:|---:|---:|---:|
| 7 | .387 | .455 | .85 |
| 9 | 2.911 | 3.064 | .95 |
| 11 | 15.903 | 18.089 | .88 |
| 13 | 137.367 | 74.492 | 1.94 |
| 15 | 976.236 | 284.116 | 3.44 |
| 17 | 8,277.714 | 1,773.025 | 4.67 |

The observed crossover is conditional on this Python implementation, the chosen family and this machine. It is neither a universal dispatch threshold nor a practical CI speedup. No advantage in the historical number certified is attributable to the faster asymptotic algorithm.
