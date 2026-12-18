# Independent timed evaluation

**The primary improvement criterion failed.** With three truthful answers on held-out interventions, immediate strict-mass greedy certifies 28/30 versus leverage 29/30. The effect is −3.33 percentage points, descriptive project bootstrap interval [−40.00,+7.14]. The predeclared screen required at least +5 points with a positive lower limit, at least five projects and no clean errors. Do not treat a better secondary result as a replacement.

## Provenance and freeze

* [Protocol](F04C_PROTOCOL.md) committed at 386d476, [project and site inputs](../../results/F04_C/ids.json) at 01a28f5, cap clarification at f9ade71, policy implementation at 514571f, [locked panel](../../results/F04_C/panel.json) at 87f3c44, outcomes at 9e1f12d. Internal versioned freezes, without external registration. The old cap was misstated in the first protocol. We kept six and added the actual historical 5/4 rule before effects.
* First screened [BugsInPy](https://github.com/soarsmu/BugsInPy/tree/11c5f1eea954a42132cfd06bf257766a7963e0fd), [Defects4J](https://github.com/rjust/defects4j/tree/8c16da8230843cdc918eaf4ddb449637f02b83c6), its [multi-fault extension](https://github.com/coinse/Defects4J-multifault/tree/1c7e7b1615eb5ed4b2b20a43173bdc3c8caa05a1) and [MFCI](https://github.com/LiorBroideBGU/MFCI-Bench/tree/9dced3597dfecd64b992c68791bb3b695e442eb7). Individual bug checkouts, synthetic component failures or transplanted revealing sets alone cannot establish complete paired timed runs and unique natural causes. The [tree scan](../../results/F04_C/natural.json) reports filename matches only. An archive inspection then recovered a separate timed test table, evaluated below.
* No new natural co-failure attribution, human diagnosis records, paid data, learned policies or inferred symptom links. Clean interventions and cross-source transplants have distinct units and provenance. Query unavailability and flips are simulations on those records. Archived ABB timing experiments have simulated partitions.

## A. Two-site controlled interventions

Use [seven hash-pinned source releases](../../results/F04_C/sources.json), with the preselected test scopes, fresh pytest processes, hash seed zero and no auto-loaded plugins. The collector mutates imported source in memory and checks that the targeted code was compiled from the local subject. A test must pass twice originally. Tests outside the frozen passing universe do not become artificial passes. One baseline exclusion on each more-itertools run, zero on the other projects. For each retained distinct single-site kill vector require a confirming rerun. Each joint pair must have disjoint kills with exact union on all three joint runs. A shared trigger is ineligible. A timed-out or unimported candidate cannot certify a label. These are controlled intervention labels. Suppression and coincident effects can still agree at the binary verdict level.

| Project | Passing IDs | Stable distinct single kills | Timed pairs | Joint failures summed |
|---|---:|---:|---:|---:|
| more-itertools, development | 669 | 22 | 12 | 68 |
| jmespath | 42 | 13 | 3 | 17 |
| semantic-version | 52 | 23 | 12 | 55 |
| pathspec | 119 | 20 | 12 | 49 |
| wcwidth | 30 | 15 | 2 | 10 |
| packaging | 18866 | 11 | 0 | 0 |
| itsdangerous | 297 | 23 | 1 | 6 |

See [exclusions](../../results/F04_C/cohort.csv). Three development mutations timed out. Collection/process errors affected two pathspec sites and one packaging site. No packaging pair passed the size and overlap filters. We did not expand the site budget. The 30 held-out cases reuse 24 sites across five projects. They contribute 2535 test positions including 137 failures. Cases have three to six failures and exactly two constructed causes. Two projects supply 24 cases. Development yields 12/12 for all methods by budget three. No effect-based tuning.

Rank the entire retained universe by baseline median call duration versus deterministic ID hash. Use fixed joint median call times in both schedules (twice midpoints divided by twice total time). This is a cost replay. We did not time two physically reordered suites. The denominator includes passes. All policies see the same paired coordinates, never the truth. The F04-B rules retain their candidate scores with exact F04-C witnesses. The oracle prior treats all partitions as possible, including worlds with other than two blocks. Stopping requires a strict winner or exhaustion, with a proved tie left undecided. A separate partition mask verifies exact bounds against surviving worlds, including when replies are wrong. Clean simulations use the same truth for every policy and uniform is averaged over 20 seeds per case.

| Policy at three | Correct | Abstain | Mean requests | Modeled ms | Forced midpoint loss | Mean minimax bound |
|---|---:|---:|---:|---:|---:|---:|
| Leverage | 29/30 | 1/30 | 1.167 | 1.085 | .00180 | .00180 |
| Adaptive | 29/30 | 1/30 | 1.200 | .989 | .00000 | .00156 |
| Anchor | 23/30 | 7/30 | 1.300 | 1.363 | .00580 | .01481 |
| Uniform | 452/600 | 148/600 | 1.525 | 1.705 | .00598 | .01534 |
| Immediate | 28/30 | 2/30 | 1.433 | 1.290 | .00197 | .00197 |
| Budget-optimal under prior | 28/30 | 2/30 | 1.467 | 1.326 | .00197 | .00197 |

No clean errors or true ties in this held-out comparison. Forced loss uses A for nonnegative interval midpoint, otherwise B, and charges only the true opposite advantage. The bound is the smaller of the two worst losses under the transcript. Abstention itself has no assigned utility. [Paired observations](../../results/F04_C/paired.csv), [contrasts](../../results/F04_C/effects.csv) and [all paths](../../results/F04_C/policies.csv.gz).

Initial certification was 12/30. By budgets 1,2,3,4,5 leverage reaches 17,26,29,29,30 and adaptive 18,24,29,30,30. Three separate joint timing replicates each give 28/30 for both at three. At that budget the historical cap changes no held-out queried path, and no final recheck under either cap adds a certificate. Thus on this sample the added decisions come from **answers**. The stronger verifier improves confidence in sharpness but shows no additional strict decisions over the checked cap. In the primary comparison, leave-one-project-out effects range from −11.11 to +3.70 points. The paired bootstrap draws five projects with replacement, retaining all their cases and case weighting, 4000 times with seed 40403. This is a fragile description with five clusters.

### Cost and reliability

The measured median batch cost for a case is .724 s, summing the median elapsed process times for its two single-site replays, including startup. Constituent replays are reusable across pairs. This cost presupposes the two candidate sites and excludes discovery and joint validation. The modeled per-ID alternative sums the two single-intervention median call times for an ID once, caching across requests. Median all-failure modeled cost 2.406 ms. These measurements do not include diagnosis labor or guarantee isolated test feasibility. At half that case-specific proxy budget, still at most three requests, adaptive reaches 21/30 and leverage 20/30. Process scheduling and concurrent workloads affect timings.

With 25% simulated UNKNOWN, leverage obtains 511/600 correct and adaptive 498/600, zero false, with means .310 and .328 unavailable answers charged. At 10% simulated flips leverage gives 546 correct, **32 false**, 22 abstentions and adaptive 536 correct, **32 false**, 32 abstentions. Wrong but self-consistent relations violate the guarantee. A repeated request is excluded after UNKNOWN. Disturbances are deterministic per case, trial and original pair, not calibrated diagnosis probabilities. Intervals under corrupted transcripts need not cover the truth. [Summary including every budget and sensitivity](../../results/F04_C/policy_summary.csv).

## B. Timed trigger transplant, exploratory only

[Separate freeze](F04C_TIMED_EXTENSION.md) at f107079 after seeing the Chart 10 schema. [Join receipt](../../results/F04_C/join.json) at c154759 before computing outcomes. We recovered tests.csv inside [d4j_multi_sfl](https://github.com/cpg-fault-localisation/d4j_multi_sfl/tree/1fbbd864811f9fcbfa319b6b9b01461b7722faca). The public file named flitsr_lauc_time.csv instead contains version/LAUC. We read only the test table for attribution and costs. Confirmed Git blobs and matched F04-B hashes for the An, Yoon & Yoo trigger tables. No archive or trace redistributed.

Of 311 label versions, 15 lacked matching archives. The remaining 88 Closure Git LFS pointers could not be fetched as media (proxy CONNECT 403, sample GitHub LFS batch request also 403). Another 18 versions failed group checks, 19 had invalid or repeated normalized IDs, 27 did not match the complete failure set and three repeated eligible partitions. The 141 retained versions comprise 1 Chart, 37 Lang, 98 Math and 5 Time, totaling 371019 test positions with 1164 failures. Exact name joins connect published trigger IDs, never infer groups from similar names. Timings are recorded under instrumentation. Complete here means all PASS and FAIL rows in that execution table. No independent proof of source revision equivalence beyond project/version and exact identity checks, unique physical etiology or inclusion of every upstream test.

At zero requests 25/141 certify. At three, anchor reaches **45/141**, adaptive 39, leverage 38 and uniform 812/2820 trials. On the 52 versions with ≤6 failures the budget-prior policy reaches **40/52**, immediate 34, anchor 33, adaptive 30 and leverage 29. Of the 40 optimal-policy successes, 31 are Math. No false decisions conditional on the source labels. A separate uncapped F04-B sign check confirmed both weak-sign events on every terminal transcript. These gains do not establish dominance on a new population. The broader panel actually favors anchor and the small-panel oracle advantage does not carry to the interventions. See [individual results](../../results/F04_C/timed.csv) and [summary](../../results/F04_C/timed_summary.csv).
