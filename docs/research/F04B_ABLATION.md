# Ablation and sensitivity

These are paired descriptive comparisons with equal unit budgets, the same latent mapping per case, and shared verification settings unless explicitly removed. The first three columns use the primary panels. The last is a separate exploratory extension. Percent correctly certified at budget 10, rounded to two decimals.

| Policy | ABB | MFCI | Injected | Transplant |
|---|---:|---:|---:|---:|
| Adaptive | 51.15 | 28.03 | 89.13 | 13.84 |
| Remove witness preference (leverage) | 51.83 | 26.01 | 89.13 | 10.73 |
| Witness only, no residual score | 46.44 | 21.21 | 86.96 | 9.34 |
| Ignore negative evidence in bounds | 42.43 | 0 | 58.70 | 0 |
| Static adaptive list | 49.20 | 25.51 | 86.96 | 12.11 |
| Reverse final tie rule | 51.38 | **29.04** | 89.13 | 12.80 |
| Anchor | 46.44 | 19.70 | 86.96 | 7.61 |
| Fixed | 45.87 | 18.43 | 86.96 | 9.00 |
| Uniform | 46.22 | 17.42 | 84.78 | 8.30 |
| Displacement using coordinates | 48.62 | 17.93 | 84.78 | 5.54 |
| Displacement using dense ranks | 48.51 | 16.92 | 82.61 | 5.88 |

The last two rows isolate coordinate magnitudes for the disagreement policy. Only ABB here uses timings. Dense ranks on contracted components also remove gaps. Witness-only still uses the common coordinate shortlist when m>24. These are partial mechanism ablations. The reverse tie ablation beats the primary policy on MFCI. We did not change the primary policy. Failure-only APFD makes the one-block mapping a tie because both first failures are at rank 1. Any collection of only positive truths preserves it. Zero strict certification follows analytically in both failure-only panels.

## Curves and narrower regimes

| Requests | 0 | 1 | 2 | 3 | 5 | 10 |
|---|---:|---:|---:|---:|---:|---:|
| ABB adaptive | 29.82 | 35.78 | 40.14 | 42.20 | 44.72 | 51.15 |
| ABB leverage | 29.82 | 36.81 | 39.45 | 41.86 | 45.18 | 51.83 |
| ABB material adaptive | 0 | 8.56 | 17.12 | 20.21 | 25.34 | 39.04 |
| MFCI adaptive | 0 | 0 | 6.06 | 8.33 | 14.65 | 28.03 |
| Injected adaptive | 32.61 | 50.00 | 54.35 | 67.39 | 78.26 | 89.13 |

[All budgets](../../results/F04_B/curves.csv) · [Secondary metrics](../../results/F04_B/secondary_curves.csv) · [Transplant curves](../../results/F04_B/transplant_curves.csv) · [Trees](../../results/F04_B/tree.csv).

* Small ABB (≤5 failures, 406 assignments) saturates at 75.62% by 10 across all clean full-evidence methods. With only two requests sign information gain reaches 74.14%, expected-cost optimal 73.65%, EC² 72.91%, adaptive 72.41%. A full-resolution optimum need not maximize early coverage. The small prior is diagnostic. Many initially determined or tied cases limit separation.
* On the historical material subset leverage reaches 40.75% vs adaptive 39.04% and uniform 27.74%. On first-by-name ABB, adaptive reaches 56.16%, leverage 55.70%. For the other five recorded method/metric comparisons per stream the two-bin adaptive rates range from 18.02% to 76.44%. These share cycles and are sensitivity analyses.
* ABB two-bin coverage is 236/436 vs 210/436 with ceil(sqrt(m)) bins. Four extra paired draws per model and cycle give 51.40% adaptive vs 51.61% leverage, 46.24% uniform and 46.62% anchor. [Additional draws](../../results/F04_B/repeats.csv) do not increase independent system count.
* In MFCI, adaptive coverage for 2, 3, 4 and 5 component bugs is 38/58, 57/107, 13/97, 3/134. In CPython, for failure fractions ≤.10, (.10,.50], and (.50,1), the counts are 21/23, 13/16 and 7/7. These natural strata confound project, fault complexity and test count. [Strata](../../results/F04_B/strata.csv).
* [Endpoint cap](../../results/F04_B/caps.csv) is a post-hoc solver check on 40 ABB all cases with 6–9 failures and at least five cross-bin pairs under the two-bin assignment. Take five seeded true negatives. At cap 1 (no cuts), 10 otherwise decidable cases are lost, mean excess width .11795. Cap 4 loses one (.00897). Cap 6 has zero mean excess here although only 95% have both witnesses attained by the restricted solver. Exactness flags are sufficient, not necessary. These cases do not establish sharpness at scale.

## Mistakes and unavailable diagnoses

ABB has 872 paired case-worlds. Truthful adaptive gives 446 correct and zero false, with 3,841 requests. Under 25% simulated missingness there are 407 correct, zero false, 465 abstentions and 995 unavailable replies in 4,001 charged requests. At 10% simulated flips there are 437 correct, **19 false** and 416 abstentions in 3,802 requests. Logical closure does not detect plausible false answers. These are artificial perturbations.

Post-hoc, deleting any one answer and taking the hull across repairs on the original stopped transcript gives 260 correct and zero false, exactly the initial wins. Dropping the decisive last answer typically recovers the undecided predecessor. To avoid this stopping artifact, [continuation](../../src/f04b/continue_guard.py) keeps asking unresolved pairs until the guarded test succeeds, questions run out or budget 10 is spent. It recomputes the current capped interval rather than intersecting past bounds. Coverage rises to 306/872 correct, 2/872 false, 564 abstentions and 5.014 requests on average. Both errors were outside the one-flip promise. No false certificate in the 771 transcripts with at most one error. This extension has its own stopping time and was motivated by a negative result. It does not validate a field error model. See [original guard](../../results/F04_B/guard.csv) and [continued guard](../../results/F04_B/guard_continue.csv).

## Can more computation recover the abstentions?

We reconstructed every clean budget-10 abstention of adaptive and leverage across the main and transplant runs. We checked counts and both saved endpoints, kept the questions fixed and applied the [sign-only check](F04B_THEORY.md) with a ten-vertex limit. This is a post-hoc audit. It leaves the registered curves and query costs unchanged.

| Same transcripts | Adaptive abstentions | Strict wins missed by verifier | Leverage abstentions | Strict wins missed by verifier |
|---|---:|---:|---:|---:|
| ABB | 426 | 1 | 420 | 1 |
| ABB first | 377 | 0 | 381 | 1 |
| MFCI | 285 | 4 | 293 | 6 |
| Injected | 5 | 0 | 5 | 0 |
| Transplant | 249 | 5 | 258 | 7 |

[All 2,699 transcripts](../../results/F04_B/sign_audit.csv) have a conclusive audit. In 2,674 cases both weak signs remain possible, including worlds with ties. The other 25 permit a strict certificate missed by the original endpoint cap. No extra diagnoses were needed for those 25. These are policy runs on overlapping cases, not independent builds. A more expensive final check alone does little to change the observed ordering. A different solver throughout could still change *which pairs are asked*.
