# Reviewer challenge | What remains after removing known machinery?

This is an adversarial self-review. No external reviewer was consulted.

**Strongest defensible submission claim.** The paired first-detection objective admits a threshold solver exponential only in the number of conflict endpoints plus one. Its small representative pool makes it possible to check signed ranking decisions from a partial diagnostic transcript.

## Objection 1. Is this just weighted coloring followed by fractional programming?

Yes at the problem level. Give every independent set S value q(min b − min a) − p, forbid all other coalitions, and solve weighted complete set partitioning. The outer ratio update is Dinkelbach. Even the choice of parameter is generous. A star can have vertex cover one and arbitrarily many conflict endpoints. Our theorem gives no small-core guarantee there.

The substantive step is that an isolated outsider can contribute through a single representative per core block. All other mass has an explicit baseline. At each possible core b minimum the ordering becomes independent of the a minimum. This gives a union of at most r² outsiders before the assignment DP. Once the reduction is given, the prefix argument resembles ordinary exchange in bipartite matching. A previous representative-set theorem for the same two extrema and forbidden pairs could subsume the result. We have not ruled this out. The comparison against a generic subset DP only establishes a benefit over that implementation. At n=8 and r=7 it even loses. Priority and competitiveness against specialized coloring, set-partitioning solvers and modern integer programming are open.

## Objection 2. Is acquisition just a standard decision tree?

Write a row for each partition, a Boolean column for each pair and a label for the sign. This gives ordinary decision-region determination. Any certificate is a set hitting opposing rows. F04-A restricts to affirmative answers. Its certificate length can badly understate diagnosis cost. The quadratic path lower bound is specific to a realizable ranking family. It does not make the general decision problem new.

The proposed rule is myopic. An adversary forces depth at least five on an instance solvable in four. Its score-only ablation wins on ABB and ties on injection. Reversing tied choices improves MFCI. Reject any claim of dominance or near-optimality. The defensible empirical finding is that mixed evidence and pair choice can matter, with small or inconsistent incremental value from witness preference.

## Objection 3. Could an implementation limit explain the abstentions?

For the two principal policies, a second sign test found 25 missed strict decisions on 2,699 final abstentions. The remaining transcripts allow both weak signs. This removes final verification cost as the main explanation on these fixed paths. It leaves open the earlier effect of a restricted candidate list or relaxed witnesses on acquisition. The comparison at exact small sizes has a ceiling effect. A stronger competitor would optimize budget-specific coverage using a justified prior or actual verification costs.

## Objection 4. What did a query buy a practitioner?

The clean oracle assumes a stable, unique fault per failure. We do not observe the latency, probability of obtaining a diagnosis, correlation of mistakes within a ticket, or cost of investigating a negative relation. Repeated unavailability can leave every alternative alive. Even a consistent answer can be wrong. In the noisy development experiment 19 strict certificates were false. Continuing with a one-error guard reduced false decisions to two while reducing correct decisions from 437 to 306. Both errors exceed the stated promise. Without an independently supported error budget this is a sensitivity analysis.

## Objection 5. Is external validity mostly an artifact of the response generator?

The ABB execution coordinates are real, its diagnostic labels are simulated. External orders are artificial. Two external panels only rank failing or revealing tests, where all-positive evidence always allows a tie. That makes the positive-only comparator structurally weak. The intervention filters select stable, disjoint, jointly observable mutants. They remove precisely the masking and overlap that challenge the model. Components, projects and triggers recur. A paired bootstrap cannot manufacture independent replications. Restrict claims to the defined estimands.

**Recommendation.** Retain the conditional verification result and publishable negative examples as research assets. Reject a broad acquisition or deployment claim. A competitive submission needs both a closer equivalence audit and an independent timed evaluation with evidence provenance and realistic costs. See [decision](F04B_SCIENTIFIC_DECISION.md).
