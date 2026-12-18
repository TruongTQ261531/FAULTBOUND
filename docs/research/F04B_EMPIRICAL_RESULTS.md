# Results | What can ten diagnoses decide?

**Mixed evidence helps, but the proposed witness preference does not consistently beat a simpler score rule.** Truthful certificates are logically valid under the partition assumptions. The practical bottleneck is how often one can obtain a decisive transcript, particularly with many faults. These comparisons measure query counts, not engineer-hours.

![Budget curves](../../results/F04_B/budget.png)

## Primary contrasts

Outcome is correct strict certification by budget 10 over **all** cases, including ties and initially decided cases. Numbers in parentheses are paired percentage-point effects with 95% cluster percentile intervals. Each uniform trial uses the same world as the other policies. Leverage was the strongest general comparator at 10 among uniform, fixed, anchor, rank, cost, witness and leverage on these four complete panels. Alternative tie order is reported separately. Selecting the largest observed comparator induces selection uncertainty. Intervals are descriptive and unadjusted.

| Panel | Adaptive | Uniform and effect vs uniform | Leverage and effect vs leverage |
|---|---:|---:|---:|
| ABB duration–ML APFDc | 446/872 (51.15%) | 403/872 (+4.93 [3.21, 6.77]) | 452/872 (−0.69 [−1.83, 0.46]) |
| MFCI failure-only APFD | 111/396 (28.03%) | 69/396 (+10.61 [7.78, 16.67]) | 103/396 (+2.02 [0.26, 6.09]) |
| CPython injected APFD | 41/46 (89.13%) | 39/46 (+4.35 [0.00, 12.77]) | 41/46 (0.00 [−6.00, 5.77]) |
| Defects4J transplanted triggers, exploratory APFD | 40/289 (13.84%) | 24/289 (+5.54 [2.91, 12.65]) | 31/289 (+3.11 [1.72, 7.19]) |

At B=10 the ABB policy uniquely succeeded against leverage on 11 assignments and lost on 17. The MFCI counts were 16 and 8. Thus the latter net advantage is only eight constructed builds. On CPython one win and one loss cancel. Always keep panels separate. See [contrasts](../../results/F04_B/contrasts.csv), [additional replication](../../results/F04_B/transplant.txt) and [raw budget summaries](../../results/F04_B/curves.csv).

No false certificates occurred with truthful answers in the executed panels. All figures below are adaptive means at 10, including stopped trajectories. Conditional cost includes zero-request wins. Width is U−L, regret is the worst-case loss upper bound for choosing the minimax deterministic action. When the solver hits the cap both can exceed their sharp counterparts.

| Panel | Abstain | Mean queries | SAME | DIFFERENT | Queries given correct | Width | Regret | Both extrema proved |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ABB | 48.85% | 4.405 | 1.578 | 2.827 | 1.621 | .372 | .100 | 74.08% |
| F04-A material subset | 60.96% | 7.774 | 2.788 | 4.986 | 4.298 | .628 | .171 | 53.77% |
| MFCI | 71.97% | 8.465 | 3.235 | 5.230 | 5.270 | .440 | .152 | 52.02% |
| CPython | 10.87% | 2.717 | 1.500 | 1.217 | 2.195 | .187 | .009 | 95.65% |
| Transplants | 86.16% | 8.599 | .955 | 7.644 | 7.000 | .401 | .158 | 30.45% |

ABB had 123 true ties across 872 assignments, MFCI 22, CPython 3 and transplants 65. Known ties remain abstentions. The raw sign is recorded even when abstaining. As a separate diagnostic, using the midpoint of the saved decimal interval to force a direction (ties choose A, true ties counted wrong) yields 76.15%, 78.54% and 91.30% accuracy for ABB, MFCI and CPython. These guesses have no certification guarantee. For reversal exclusion on the 146 historical material cycles × two assignments, 37.67% exclude a challenger margin ≥.02 under the transcript. This directional question can disagree with identifying a winner favoring the challenger.

## ActiveMQ and the cost of asking the wrong question

PR-1010 and PR-1013 already certify the refit at zero questions. On PR-1012, for QTF minus refit, all **17** possible individual SAME answers involving BrokerQueueNetworkWithDisconnectTest (failure index 17) have sharp lower bound +0.0561741244. All **17** individual DIFFERENT answers preserve −0.0679021903 as the sharp lower bound. Their upper bounds range from +0.57793021 to +0.66098001. No individual negative answer certifies a winner or excludes a reversal of .02. [Exact fractions and witnesses](../../results/F04_B/critical.csv).

Under the two-bin simulation adaptive asks (4,17), gets SAME and ends. Under the square-root regime seven consecutive negatives precede SAME(2,17). The policy stops at eight. In the all-singleton and adverse two-block worlds, its first ten questions all concern 17 and all answers are negative. The two true winners differ. **Even 17 negative answers incident only to this class cannot distinguish these two worlds.** This failure does not depend on the endpoint cap. Verification of a relation among other failures would distinguish these particular worlds, though not necessarily settle the full ranking. [Paths for eight policies](../../results/F04_B/critical_paths.csv). These are conditional results, never fault attribution.

## Precision, variation and external transfer

We resampled 4,000 times at seed 40427, pairing outcomes before resampling. Each selected cluster contributes all its rows, preserving case weighting. ABB groups the two assignments by cycle within system, MFCI uses 21 dataset/project groups, injection uses seven modules and transplantation five projects. Small cluster counts and repeated components make intervals fragile. The ABB bootstrap is conditional on these two systems. A circular block sensitivity, within each system in observed cycle order, used lengths 5, 10, 20. At 20, the ABB intervals are [+2.98,+6.88] points vs uniform and [−1.61,+0.23] vs leverage. Leaving one MFCI cluster out gives +1.56 to +3.63 points vs leverage. Equal-weighting clusters gives +9.42 points, reflecting small groups with extreme proportions. [Sensitivity](../../results/F04_B/dependence.csv). These cannot quantify uncertainty across all CI projects.

Paint Control reaches 72.66%, IOF/ROL 30.41%. On MFCI the corresponding breakdown is Defects4J 75/150, Bears 16/150 and BugSwarm 20/96. In the additional revealing-test panel, the counts are Chart 7/20, Closure 4/102, Lang 3/61, Math 24/101 and Time 2/5. No reliable system-independent effect emerges. The seven CPython modules come from one interpreter project. Generalization to independently adjudicated, naturally co-occurring faults with full costs remains untested.

## Correctness and compute

[Unittest report](../../results/F04_B/tests.txt) covers seven test methods, including all closed states through five vertices with two coordinate families each. 4,082 state/coordinate checks, 32,894 compatible worlds. Independent restricted-growth enumeration uses direct minima and does not use the solver transformation. Randomized checks include 320 trajectories through seven failures with ties, zeros, ID changes, extreme integers and threshold boundaries, plus 200 trimmed vs full checks. Guard tests cover every binary transcript on six pairs for error budgets 0–2. Additional [probes](../../results/F04_B/probes.txt) validate 1,099 labelled graphs up to five vertices and give reproducible counterexamples. Zero unexplained exact disagreements. These tests are finite, not a proof.

On Linux with four CPU equivalents, the main 2,180 case-world run wrote 382,184 budget rows in 60.36 s, max RSS 46,472 KiB for the parent and 28,640 KiB for the largest worker. These are separate high-water marks, not a simultaneous process-tree measurement. The 4,330 secondary observations took 123.80 s, 664,180 retained rows. The transplant panel adds 38,137 rows. [Timing](../../results/F04_B/timing.csv) is summed elapsed worker time per policy (despite the legacy cpu_wall_ms field name). Median adaptive clean trajectory 1.20 ms, p95 44.64 ms. Memoized states shared across policies in fixed order make such per-policy times descriptive only.

[Threshold benchmark](../../results/F04_B/kernel.csv) uses a conflict path covering r vertices including the b-minimizer, seven seeded coordinate pairs per cell, shuffled solver order and exact objective equality checks. At n=14, r=7 median generic DP 267.01 ms, full outside DP 1.38 ms, trimmed 1.29 ms. At n=1,000, r=7 full 88.94 ms vs trimmed 11.06 ms. At n=8, r=7 generic actually wins at 0.68 ms vs trimmed 1.21 ms. Timings concern one threshold, neither complete ratio bounds nor adaptive sessions, and were taken on shared hardware during other computation.
