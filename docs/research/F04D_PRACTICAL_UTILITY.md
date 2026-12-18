# What the verifier changes

A strict result certifies a paired ranking for every compatible partition given the model and truthful answers. A pair of extreme scenarios agreeing in sign does not have this property. A ranking analyst can request more evidence or withhold the conclusion. No study here measures adoption or money saved.

## Fixed comparisons

The [protocol](F04D_PROTOCOL.md) precedes the new outcomes. Compare increasing repaired median call cost (lexical tie) against SHA-256 order of F04D| followed by the test ID. Costs for both orders are twice the median joint call duration. The common scaling cancels. For the 141 older timed transplants and three Closure records retain the F04-C lexical and 404C hash orders and recorded costs. The reference sign is the exact paired APFDc difference for the two repair labels or the recorded transplant groups.

Use unchanged leverage and stop at strict certification, proved tie or exhaustion. Carry decisions forward. Re-evaluate each truthful transcript with no answers, SAME only, and the F04-B endpoint cap (5 for original m≤5 and 4 otherwise). This isolates verification at fixed answers. The capped comparison uses the archived solver at the current state. No alternative acquisition path is given extra questions. The F04-D interval and F04-C lazy sweep agree on every clean replay. All clean strict claims match the reference, and no proved ties occur in the primary timing. An abstention counts as no strict decision.

| Panel | Cases | Strict at budgets 0/1/2/3 | SAME only at 3 | Cap at 3 | Mean width 0 → 3 | Extreme agreements / unsupported / wrong |
|---|---:|---|---:|---:|---|---|
| Held historical | 22 | 13/15/15/15 | 15 | 15 | .3707 → .2938 | 19 / 6 / 4 |
| Held reconstructed | 6 | 1/1/2/3 | 2 | 3 | .5976 → .4464 | 4 / 3 / 0 |
| Development historical | 4 | 3/4/4/4 | 3 | 4 | .2755 → .1605 | 3 / 0 / 0 |
| Development reconstructed | 6 | 4/6/6/6 | 5 | 6 | .2257 → .1251 | 4 / 0 / 0 |
| Click defaults, secondary | 3 | 2/2/2/2 | 2 | 2 | .5134 → .4852 | 2 / 0 / 0 |
| Earlier transplants | 141 | 25/33/35/38 | 25 | 38 | .6105 → .5071 | 86 / 61 / 9 |
| Closure extension | 3 | 0/0/0/0 | 0 | 0 | .9099 → .8679 | 0 / 0 / 0 |

Extreme agreement requires both one-fault and singleton assumptions to favor the same schedule strictly. Unsupported counts agreements for which free exact verification cannot assert that strict sign. Wrong compares the guessed sign to the intervention mapping. In historical Click.7, Jinja.0, sqlparse.0 and marshmallow.2 (lower-case IDs in the data), agreement was wrong. All four remained undecided at three leverage questions. Verification would have withheld those claims. In marshmallow.2 the two guesses favor A, while the measured mapping gives −0.0320 and the final interval is approximately [−0.0320,+0.1506]. Replacing guesses by certification loses some correct guesses too. These are simulated reporting decisions, without evidence that engineers originally made those errors.

The held-out historical effect is +2/22 or +9.09 percentage points relative to no evidence. The paired project bootstrap range is [0,+26.67] points. Mean width decreases by .0768 [.0157,.2077]. Relative to SAME only there are zero additional strict wins but .0193 less mean width. Relative to the cap there is no gain in strict certification or width. Reconstructed cases add two over no answers, one over SAME and zero over the cap. On the earlier transplants mixed evidence adds 13 over SAME. Only two capped intervals there are loose and no strict decision changes on removing the cap. This reproduces the earlier leverage count, without superseding the earlier anchor result of 45/141.

The predeclared difficult subset (at least four failures) includes 13 historical cases across five projects. Strict decisions rise from 4 to 6 (+15.38 points, range [0,+26.67]), mean width from .5156 down to .3855. The five difficult reconstructions go from 0 to 2. With explicit correction tokens the historical count changes from 10/13 to 11/13, with two wrong extreme agreements. The one explicit reconstruction starts decided. Timing replicates use the corresponding fixed and joint call measurements, varying both the first order and costs. Historical strict counts are 12→17 and 12→15 with two wrong agreements each. Reconstructed counts are 1→3 and 1→2. The size of the apparent gain is timing-sensitive.

[Effects](../../results/F04_D/effects.csv) use case-weighted means and 4,000 draws of whole projects with replacement, seed 40404. Each draw divides by its realized case count. Percentiles are nearest ranks 100 and 3900. Five clusters give fragile descriptive ranges and the lower strict gain limit reaches zero. Fewer than five projects, including the explicit subset, reconstructions and transplant sets, support no population inference. Timing replicates and repeated corruptions add no independent projects.

## Which evidence matters

Deleting one reply and replaying the others from scratch identifies pivotal replies on the realized transcript. Both newly decided historical cases depend on one SAME answer each, (6,7) in click.6 and (2,10) in python-semver.3, indexed from zero in sorted failing IDs. The latter pair comes from feature-related patches. Held reconstructions have two cases with pivotal evidence. Single-deletion sensitivity is local and cannot prove global minimality.

A separate **post-outcome** [bounded certificate analysis](F04D_THEORY.md) uses the known mapping to find the fewest truthful answers needed. [Certificates and opposing worlds](../../results/F04_D/minimum.json) support the following counts. Null means no set of at most three suffices.

| Held stratum | 0 | 1 | 2 | 3 | >3 | Possible by 3 | Leverage by 3 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Historical | 13 | 3 | 1 | 2 | 3 | 19 | 15 |
| Reconstructed | 1 | 2 | 0 | 1 | 2 | 4 | 3 |

Of the seven historical abstentions, click.7, jinja.0, marshmallow.2 and python-semver.0 admit a short certificate. The other three require more evidence even with hindsight. For example, three DIFFERENT answers isolating failure 3 in marshmallow.2 allow the first three to split. Two SAME links within the first three plus one DIFFERENT to 3 certify the decision. This upper envelope cannot be interpreted as the coverage of an implementable policy. [Independent checks](../../tests/f04d/test_evidence.py) validate positive certificates with F04-C and use a CP-SAT hitting-set infeasibility test for all shorter budgets.

## Unavailable and corrupted evidence

Use 20 trials per case and condition. A seeded uniform value is persistent for each original pair and trial. UNKNOWN with probability .25 consumes a request and retires that pair only. A flip with probability .10 is instead asserted as if correct. The deletion hull takes the smallest lower and largest upper bound over the full transcript and each single binary deletion, without continuing acquisition. With at most one wrong reply, one of those logs consists entirely of true assertions, proving coverage. No such guarantee holds for two mistakes. Noise is simulated. There is no claim that these rates describe CI.

| Panel | Trials per condition | Strict with UNKNOWN | Strict with flips / wrong | Guarded strict / wrong | Correct strict lost to guard |
|---|---:|---:|---|---|---:|
| Held historical | 440 | 293 | 315 / 13 | 260 / 0 | 42 |
| Held reconstructed | 120 | 42 | 59 / 0 | 20 / 0 | 39 |
| Earlier transplants | 2,820 | 719 | 882 / 21 | 500 / 0 | 361 |
| Closure | 60 | 0 | 0 / 0 | 0 / 0 | 0 |

The guard blocks all 13 historical errors in these draws but gives up every improvement over the initial free count. Two historical trials had multiple flips. No clean or UNKNOWN-only false certificate occurred. Asserting an unverified label can create a decisive but incorrect result. Early stopping on that label can further reduce the available evidence. A guarded policy collecting new answers was not evaluated.

[Replay](../../src/f04d/utility.py) · [8,468 budget/trial rows](../../results/F04_D/utility.csv.gz) · [timing comparison](F04D_BENCHMARK.md) · [provenance](F04D_DATA_VALIDATION.md). Verification takes milliseconds or less in most small cases. Building the intervention evidence takes seconds per case plus identifying candidate changes. There is no measured end-to-end CI saving. The F04-C primary policy comparison remains failed.
