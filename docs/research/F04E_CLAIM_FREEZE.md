# Manuscript scope frozen after F04-E

**Working title** — When Agreement Misleads in Test-Case Prioritization

## Gap

Two evaluation schedules can agree on a winner under both a single shared cause and a distinct cause per failure. A reviewer who sees only these scenarios cannot tell whether the same ordering holds under intermediate assignments. Evidence about common and separate causes is costly and incomplete. We study what a ranking analyst can justify from two fixed schedules and a partial diagnostic record, including explicit assignments that defeat a proposed claim.

## Research questions

1. **RQ1.** How often do the two extreme assignments agree, when is their agreed sign unsupported, and when does it disagree with the retrospective repair labels?
2. **RQ2.** Under which evidence and cost assumptions can both extrema be computed exactly and explained by complete fault assignments? What do the cover and outsider neighborhoods control?
3. **RQ3.** At matched evidence budgets, how many strict decisions are retained or recovered, which correct guesses are withheld, and what is the gap to hindsight?
4. **RQ4.** Where do numerical span and graph structure make each exact implementation competitive? How do resource exits affect coverage?

## Contributions to state in the abstract

* An audit of paired APFD and APFDc comparisons under a shared unknown mapping, with attainable endpoints, an explicit abstention rule and contrary witnesses.
* A constructive reduction for mixed diagnostic evidence. It separates reusable domination from profitable minimum providers and yields a bounded-weight base-two corollary and a deterministic arbitrary-integer alternative. A schedule construction gives NP-completeness at zero threshold.
* A reproducible retrospective evaluation that quantifies mistakes prevented from being reported, correct guesses withheld and coverage regained. A separate solver study delineates when the faster asymptotic bound transfers to measured runtime.

## Claim–evidence matrix

| ID | Frozen statement | Evidence | Boundary |
|---|---|---|---|
| C1 | Agreement at both extremes is insufficient for a strict paired conclusion. | [Historical rows](../../results/F04_E/histories.csv), [F03-R example](../../results/F03_R_20261218_191926/F03_R_RECEIPT.md) | The examples establish possibility. The rates belong to specific schedules and intervention labels. F03-A remains FAIL_REPLAY. |
| C2 | Of 22 historical pairs, 19 agree, 6 of those are unsupported and 4 of those 6 are wrong. | [Independent reconstruction](../../src/f04e/histories.py), [selection](F04D_DATA_VALIDATION.md) | The other 2 unsupported guesses were correct. Ten pairs have two separate issue reports, one with a misleading agreement. |
| C3 | Truthful leverage gives 13/15/15/15 strict decisions at budgets 0/1/2/3. All four incorrect agreements remain undecided. | [Budget audit](../../results/F04_E/histories.txt), [paired estimates](F04D_PRACTICAL_UTILITY.md) | No additional strict claims over SAME-only or the B cap at three on this panel. Never describe the four as corrected winners. |
| C4 | With the mapping known, 19 historical decisions have a certificate of size at most three. | [Minimum certificates](../../results/F04_D/minimum.json) and [offline checks](../../results/F04_E/history.txt) | Hindsight only. This 19 differs conceptually from the 19 extreme agreements. |
| C5 | Both extrema and witnesses are exact in the partition model. | [Theory](F04E_THEORY.md), [exhaustion](../../results/F04_E/tests.txt) | Require aligned costs, fixed outcomes, truthful relations and equal-weight disjoint detected faults. No unresolved or capped solve counts as exact. |
| C6 | `O*(2^(k+t))` bit time suffices for APFD and APFDc with polynomial effective span. | [Sections 2–6](F04E_THEORY.md), [BHK audit](F04E_PRIOR_ART.md) | `O*` hides polynomial input factors. M is numerical. No arbitrary-bit base-two or priority claim. |
| C7 | Exact existential strict and weak sign are NP-complete even on equal-cost complete schedules. | [Reduction and audit](F04E_PRIOR_ART.md), [transfer tests](../../tests/f04e/test_partition.py) | No ETH-based tightness, SETH or necessary enumeration claim. |
| C8 | D is the strongest complete practical control on the main grid. E crosses over on a separate low-span family. | [Full results](F04E_VALIDATION.md), [primary](../../results/F04_E/bench.csv), [exploratory](../../results/F04_E/scale.csv) | Guard exits count separately. Three trials per scaling size. No field or end-to-end speed claim. |

## Threats to validity

**Construct.** Retrospective single and joint reversions with later tests isolate operational effects. Multiple causes per execution, hidden defects, unequal severity and changing runtime under reordering invalidate parts of the model. Issue linkage strengthens evidence of intent only. A duration-versus-hash contrast cannot represent all production TCP comparisons.

**Internal.** The two schedules use the same test IDs, weights, labels and diagnostic transcript. The E implementation shares D's promotion and optional support selection. Independent direct worlds, explicit witnesses, full untrimmed controls and separate historical endpoint implementations mitigate correlated errors. Repeated timings and order perturbations change the apparent frequency of misleading agreement. Assertions require integer arithmetic and a positive normalization.

**External.** The source screen kept separable, testable changes. It excludes unstable and interacting failures. Historical cases share patches and span five projects. Six reconstructed pairs, earlier simulated and injected cohorts and the transplant data answer different questions. Keep denominators separate. E reuses D's observed outcomes. It provides a computational check on existing evidence.

**Conclusion.** The project-level uncertainty range for the two added claims includes zero. Descriptive timing comparisons involve censoring and small samples. Real pair-availability, delay and error rates were not measured. The latest theoretical alternatives and earlier priority remain under review. A strong practical comparison must include the cheaper D and small-case methods.

## Manuscript outline

1. **Motivating example.** Walk through marshmallow.2, display both agreeing extremes, the repair mapping and an interval spanning zero. State the intervention caveat immediately.
2. **Background and related work.** Introduce paired scores, root-cause uncertainty, domination, weighted color cost, BHK and decision regions. Include a short overlap table.
3. **Problem and certificates.** Define admissible worlds, strict and weak signs, threshold units, abstention and constructive counterexamples. Show the five-test unsafe deletion example.
4. **Algorithms and complexity.** Separate the signed anchor proof from the labelled-slot corollary. Present the charge invariant, local tests, bit limits and reconstruction. Give the zero-threshold coloring reduction. Keep speculative complexity claims out of the abstract.
5. **Study design.** Show the 65-pair screening flow, frozen schedule comparison and matched-query controls. Mark interventions, timing replicates and post-outcome screens. Specify solver budgets and exclusions before plotting runtime.
6. **Results.** Put RQ1 and RQ3 first. Display four withheld errors and two initially withheld correct guesses together. Answer RQ2 and RQ4 with a scope table, exact checks, raw resource exits and separate scaling panel.
7. **Discussion and limits.** Explain when an analyst should withhold a claim, when a diagnostic answer suffices, and why a cheap solver may be preferable. Include failed B/C acquisition comparisons.
8. **Artifact appendix.** Provide a single offline command, historical pins, seed construction, explicit proofs, oracle sources and all censored rows. Keep the source-formula challenges in a technical note unless directly needed.
