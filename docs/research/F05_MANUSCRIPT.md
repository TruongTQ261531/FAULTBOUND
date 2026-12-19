---
title: "When can a test prioritization study declare a winner?"
subtitle: "A FAULTBOUND audit of incomplete fault attribution"
date: "F05 • Internal verification draft"
---

## Abstract

Test prioritization studies sometimes compare orders twice, once assuming a shared cause for all failures and once assuming a distinct cause per failure. Agreement does not establish that the same order wins under intermediate assignments. FAULTBOUND computes the least and greatest paired APFDc differences consistent with partial diagnostic evidence and returns a fault assignment attaining each. We applied an internally frozen comparison of Additional Coverage and Quickest Test First to 41 eligible historical repair pairs from six new Python projects. **All 30 agreements were certifiable without questions.** We observed no incorrect agreement on this panel. Of 11 disagreements, two became decidable after one simulated truthful reply each. Both came from humanize. Nine remained unresolved after three questions each. The comparison uses later tests and retrospective timing and coverage. Its contribution is a checkable account of what the evaluator could justify on each case, including the limits of a previously observed failure mode.

## What can a pair of test orders establish?

Suppose a regression suite reports six failures. Counting each test separately gives a method six opportunities to earn early-detection credit. If one change caused all six, only the first detection matters. A third possibility is that a subset shares a cause and the others expose another fault. The first detector of each fault may differ between orders. This is why checking the first two scenarios alone can be misleading even when both produce the same winner.

We study a decision made by an evaluator after tests have run. The evaluator has two complete schedules, a common cost vector and some diagnostic evidence. Can the evaluator defend a strict ranking, and what concrete attribution contradicts it if the answer is no? Our questions separate the reliability of common evaluation scenarios (RQ1), the construction of attainable bounds (RQ2), the cost of withholding a claim and the value of subsequent evidence (RQ3), and the choice of an exact implementation (RQ4).

### RQ2. A certificate about one shared mapping

Let $F$ be the nonempty set of failed test IDs. Each execution in $F$ belongs to exactly one block of a partition $P$. Blocks denote equally weighted, detected faults. A world uses the same partition in both orders. Passing tests contribute elapsed work. Following the cost-sensitive prioritization literature [1,2], the two orders are permutations of the same suite with fixed verdicts and nonnegative integer costs $c_i$ of positive sum $T$. Write $a_i$ and $b_i$ for twice the work before test $i$ plus its cost in the respective order, and $D=2T$. Under the midpoint convention, each fault contributes one minus its earliest midpoint divided by $T$ to the average area. Subtraction gives

$$
\Delta(P) = \mathrm{APFDc}_A(P)-\mathrm{APFDc}_B(P)
=\frac{\sum_{S\in P}(\min_{i\in S} b_i-\min_{i\in S} a_i)}{D\,|P|}.
$$

For APFD, use one-based ranks and $D$ equal to suite size. The common half-test correction cancels. The minimizing IDs in a block may differ. Using separate best-case mappings for the two terms would change the question.

Contract each connected component of SAME replies. Give it the minimum of each coordinate independently. Project DIFFERENT replies to undirected edges between components, deduplicate edges and reject loops. UNKNOWN conveys no relation. Every compatible partition is a partition of these vertices into independent sets, and expansion preserves both minima and the number of blocks. The two directions establish equivalence. An inconsistent transcript cannot certify a claim.

Let $L$ and $U$ be the least and greatest attainable differences. Certify A when $L>0$, B when $U<0$, and a tie when $L=U=0$. Otherwise abstain. A partition attaining $L\leq 0$ refutes a proposed strict A win. A partition attaining $U\geq 0$ refutes a strict B win. A zero endpoint alone need only demonstrate a tie. The interval encloses a finite set, which can have gaps. No distribution over these assignments is assumed.

### Computing and checking the endpoints

For integer $p$ and positive integer $q$, give independent block $S$ weight

$$
w(S) = q (\min_S b-\min_S a)-p.
$$

The sign of the maximum total weight compares $U$ with $p/(qD)$ because every feasible partition has positive block count. Replace the trial ratio $p/q$ by the maximizing numerator divided by block count until the residual is zero. Each line of the upper envelope has slope equal to minus its block count. After a possible downward step, a strict improvement at the active line's root requires a line of smaller block count. This gives polynomially many calls. Swapping coordinates and negating gives the lower bound.

We use the earlier D algorithm [6]. For a vertex cover of size $k$, outsiders are mutually compatible. Let $t$ count their distinct neighborhoods. An outsider has baseline gain $g_i=\max(0,w(\{i\}))$. Scan zero-gain outsiders by increasing $b$, breaking ties by decreasing degree and then ID. Promote a vertex to the core unless a previous anchor has a superset of its neighborhood. Each unpromoted zero-gain vertex has a permanent destination at such an anchor. Adding it there cannot lower the block's minimum $b$ or increase its minimum $a$. Thus the core including the cover has size $h\leq k+t$.

To see why the representation suffices, keep only a core block and, if required, one outsider attaining its minimum $a$. Releasing the other outsiders can only increase its minimum $b$. A block consisting solely of outsiders is bounded by the singleton gain of an $a$-minimizer. Accumulate all outside gains once and charge a selected outsider its gain when used. In the reverse direction, restore unused positive gains as singletons and assign all remaining vertices to their permanent destinations. These inequalities give equal optima, with full witnesses. An outsider that could be restored for free can still be valuable as a minimum provider. Deleting it unconditionally is unsafe [6].

D processes optional outsiders once, assigning each to at most one compatible subset of unassigned core vertices. It completes the partition with bare core blocks. A table indexed by covered subsets suffices because future choices depend only on remaining vertices and unused outsider slots. Enumerating masks and submasks costs $O^*(3^{k+t})$ time, hiding polynomial input factors. The F04-D proof covers the frontier reduction used here. The labelled set-partitioning bound $O^*(2^{k+t})$ requires polynomial effective numerical span [5,6]. Binary nanosecond costs can violate that condition.

Even the sign question has a useful hardness check [6]. Take a graph on $m$ failures, add a universal failure and $u+1$ passes. A runs one pass, graph vertices, universal failure and remaining passes. B runs the vertices in the same order, all passes, then the universal failure. For $c$ independent graph blocks, the difference is $(u-c)/((m+u+2)(c+1))$. A strictly positive optimum with $u=\ell+1$ decides $\ell$-colorability. A nonnegative optimum with $u=\ell$ does so too. An explicit partition is a polynomial certificate. This yields NP-completeness for the existential questions even with equal costs. We make no claim of a matching exponent.

## Study design

### Sequence and sampling

We fixed the study internally in Git, with no external registration. Before examining new-project outcomes we took two development snapshots each from pyflakes and pycodestyle. All four retained stable test IDs and order over two plain runs and one separate coverage run. Of 705, 708, 767 and 761 retained tests, 702, 705, 767 and 761 respectively had nonempty production contexts. Tracing took about 5.5–9.8 seconds per suite. We also replayed the old jinja.0 case at four budgets. Its final state contracts six failures to five components with two conflict edges. Both endpoint scores matched the archived D and E transcripts. We expanded and rescored both witnesses at every budget. Multiple optimum partitions may exist.

The protocol and ten repository revisions were frozen at b630245. A second commit, bdc53fe, fixed 91 applicable pairs before executing new tests. The ten Python packages form a purposive sample outside the previous history and controlled injection panels. The unchanged history filter examined up to 300 first-parent production changes per repository from 2019 onward. It looked for repair language, excluded specified out-of-scope terms, required a Python test change, and bounded the production delta at 300 added and deleted lines. It considered gaps of one through ten production changes, recent first within gap, keeping up to ten commuting pairs per repository. The two production reversions in either order had to yield the same digest and the four states had to be distinct.

We call a pair historical when reversing both changes restores the production Python digest of the earlier change's first parent. Tests and fixtures still come from the later revision. We retain other combinations in a separate reconstructed panel. Thus 76 historical candidates and 15 reconstructed candidates entered execution. The minimum for confirmation was ten eligible historical pairs spanning at least three new projects, with at least three pairs containing three or more failures across at least two projects. With two failures the two extreme partitions exhaust the possibilities. This is a feasibility threshold. No effect size or positive finding was required.

### Obtaining a reference attribution

On each export we ran the later fixed version, the separate reversions and the joint reversion twice. We retained tests passing twice on fixed. Each retained ID needed complete, repeatable verdicts across the interventions. The separate failures had to be nonempty and disjoint. Their union had to equal the joint failures, with a remaining pass. These two failure sets give the reference partition. It is used for evaluation and simulated replies. The optimizer receives only the observed evidence. It does not assume the number of faults is two.

A separate fixed run traced production Python lines under pytest node-ID contexts, including setup and teardown and excluding collection. Every retained ID had to pass again. At least half needed a nonempty context. Per-process limits were 30 seconds plain and 60 seconds traced. Acquisition and mining were limited to 240 seconds per repository, overall acquisition and testing to 40 minutes. One environment correction was allowed for fixed collection failures before scoring. We retained the first attempt and all final exclusion reasons. There were no replacement repositories.

### One comparison and one evidence policy

Additional Coverage (A) [1,7] greedily takes the test covering the most as yet uncovered production lines. If no gain remains, reset coverage and select again. Quickest Test First (B, QTF) [3] sorts by increasing median fixed call time. Both break ties by original lexical pytest node ID. Empty contexts remain scheduled. These strategies use **retrospective fixed-baseline measurements**. We have no evidence of their availability before historical CI decisions. We simulate complete serial orders from recorded costs. We did not execute the new schedules against CI.

The evaluation cost for each ID is the sum of its two plain joint-reversion call times, twice the median. The common scale cancels. We examine two timing sensitivities, pairing each individual fixed run with the corresponding joint run. The same coverage trace is used throughout. Cases count once in the primary panel. We did not search additional orderings.

At budget zero the heuristic asserts a sign only if the single shared fault and all singleton faults give the same strict sign. We check each such assertion, counting wrong signs and already-correct guesses among withheld cases. A strict guess against a reference tie is recorded as wrong and flagged separately. Then the frozen leverage policy scores potential component merges using changes to directional bounds [6]. The simulation returns the true relation for the chosen original IDs. Stop at a strict certificate or proved tie, carrying the decision forward. Each budget counts cases in four exclusive categories. A false certificate would invalidate verification. We did not compute hindsight-optimal question sets for this panel.

D runs in frontier mode on the contracted graph. Every state is compared to the uncapped F04-B optimizer. The verifier independently integrates the fraction of detected faults over the suite, checks reference containment, and expands both attaining partitions to the original failure IDs. A separate reader uses an inverted line index to reproduce greedy choices, checks the stored scores and counts each original ID exactly once per witness. Any discrepancy overrides the accrual decision.

## Results on new projects

### RQ1. Did agreement conceal an incorrect conclusion?

The historical panel retained 41 of 76 pairs across six projects. Of these, 35 had three or more failing tests, spanning all six projects. The 82 patch positions used 66 distinct commits. In the tables, Tried counts screened pairs, Kept counts eligible pairs, and Agree counts strict sign agreements. Held counts agreements without a certificate. Wrong and Right split **only Held** according to the intervention labels.

| Project | Tried | Kept | Agree | Held | Wrong | Right |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| markdown | 10 | 0 | 0 | 0 | 0 | 0 |
| werkzeug | 1 | 0 | 0 | 0 | 0 | 0 |
| flask | 1 | 0 | 0 | 0 | 0 | 0 |
| humanize | 7 | 4 | 2 | 0 | 0 | 0 |
| python-dotenv | 8 | 6 | 3 | 0 | 0 | 0 |
| pyparsing | 9 | 0 | 0 | 0 | 0 | 0 |
| soupsieve | 10 | 7 | 7 | 0 | 0 | 0 |
| rich | 10 | 7 | 7 | 0 | 0 | 0 |
| boltons | 10 | 8 | 8 | 0 | 0 | 0 |
| yarl | 10 | 9 | 3 | 0 | 0 | 0 |
| ALL | 76 | 41 | 30 | 0 | 0 | 0 |

All 30 agreements were certified, including 28 QTF wins and two Additional Coverage wins. There were no withheld agreements, so the proportion wrong among withheld cases is undefined. The other 11 cases had opposing extreme signs. We found no instance on this primary comparison in which verification prevented reporting an incorrect agreement. This result meets the frozen data and verification criteria, with no requirement to observe a mistake.

### RQ3. What did the simulated replies change?

Win denotes a correctly certified strict winner, Tie a proved tie, Open an unresolved case and False an erroneous certificate of either kind. Requests counts the cumulative simulated questions actually asked. The same cases recur at each budget.

| Budget | Win | Tie | Open | False | Requests |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 | 30 | 0 | 11 | 0 | 0 |
| 1 | 32 | 0 | 9 | 0 | 11 |
| 2 | 32 | 0 | 9 | 0 | 20 |
| 3 | 32 | 0 | 9 | 0 | 29 |

At budget one, each of the eleven open cases received one question. DIFFERENT(0,4) in humanize.2 and DIFFERENT(0,3) in humanize.6 certified QTF. Both gains came from the same project. The next 18 questions yielded no further strict decisions. The nine open cases at budget three comprise three in python-dotenv and six in yarl. The four categories sum to 41 per row. No false certificate was observed at any budget.

**Worked historical example.** In humanize.6, four of 288 retained tests failed. In failure-index order, the doubled midpoint vectors were

$$
\begin{aligned}
a &= (2948305,25925392,158529586,310186188),\\
b &= (4798645,3485742,15773684,25190574).
\end{aligned}
$$

Here $D=1156349584$. A single fault gives $537437/D>0$. All singletons favour QTF. With no evidence the lower endpoint is $-142404693/D$, attained by $\{0,1\},\{2\},\{3\}$. The single block attains the upper endpoint. Learning that 0 and 3 differ rules out that block. The new upper endpoint is $-10294655/D$, attained by $\{0\},\{1,2,3\}$, and the lower endpoint stays fixed. Every surviving attribution favours QTF. The reply establishes a decision even though the endpoints are still distinct.

### Timing sensitivity

| Timing | Agree | Held | Wrong | Right | Wins at 0/1/2/3 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Median | 30 | 0 | 0 | 0 | 30 / 32 / 32 / 32 |
| Run 1 | 31 | 1 | 0 | 1 | 30 / 32 / 32 / 32 |
| Run 2 | 31 | 1 | 0 | 1 | 30 / 32 / 32 / 32 |

The two individually withheld agreements were correct under the reference, python-dotenv.2 in run 1 and python-dotenv.3 in run 2. The same numbers of certified wins can conceal changes in case identity. The three rows are measurements of the same 41 pairs.

### Reconstructed combinations, reported separately

These seven pairs passed the intervention screen but the joint production digest differed from the earlier parent. They play no role in historical confirmation.

| Project | Tried | Kept | Agree | Held | Wrong | Right |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| markdown | 0 | 0 | 0 | 0 | 0 | 0 |
| werkzeug | 2 | 1 | 1 | 0 | 0 | 0 |
| flask | 7 | 2 | 2 | 0 | 0 | 0 |
| humanize | 3 | 2 | 2 | 1 | 0 | 1 |
| python-dotenv | 2 | 2 | 1 | 0 | 0 | 0 |
| pyparsing | 1 | 0 | 0 | 0 | 0 | 0 |
| soupsieve | 0 | 0 | 0 | 0 | 0 | 0 |
| rich | 0 | 0 | 0 | 0 | 0 | 0 |
| boltons | 0 | 0 | 0 | 0 | 0 | 0 |
| yarl | 0 | 0 | 0 | 0 | 0 | 0 |
| ALL | 15 | 7 | 6 | 1 | 0 | 1 |

| Budget | Win | Tie | Open | False | Requests |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 | 5 | 0 | 2 | 0 | 0 |
| 1 | 5 | 0 | 2 | 0 | 2 |
| 2 | 6 | 0 | 1 | 0 | 4 |
| 3 | 6 | 0 | 1 | 0 | 5 |

The one withheld agreement was humanize.8. Both extremes favoured Additional Coverage. A contrary assignment $\{0,2\},\{1\}$ attains $-44375637/3145998248$. The intervention assignment $\{0,1\},\{2\}$ attains $689269051/1572999124$. A DIFFERENT reply on (1,2) leaves both assignments possible. A SAME reply on (0,1) then certifies the original correct guess. This example quantifies the cost of withholding a true statement. It is separate from the two historical gains.

### Selection losses

The first pass yielded 30 eligible pairs across the two separately analyzed strata. A single correction covered all 52 fixed collection failures. The other 39 records were unchanged. The online phase took 1,213 seconds. Work stopped at the first exclusion for a given pair. A missing single signal means that at least one individual reversion had no retained failures. A collection or process failure means the worker returned no complete usable result. The following counts use distinct denominators.

**Historical exclusions, 35 of 76**

| Reason | Cases |
| --- | ---: |
| collection/process | 13 |
| no single signal | 12 |
| timeout | 8 |
| unstable | 2 |

**Reconstructed exclusions, 8 of 15**

| Reason | Cases |
| --- | ---: |
| collection/process | 1 |
| no single signal | 6 |
| timeout | 1 |

All ten historical Markdown pairs failed collection. Pyparsing contributed eight historical timeouts, including one separate trace, and one historical collection failure. Neither project contributed an eligible pair. Flask and Werkzeug contributed reconstructed observations only. The case ledger retains phase and patch identity for these losses.

### RQ4. Why use D here?

The archived F04-E comparison [6] has 22 synthetic cells and 154 calls per method. D completed 154 and had the lowest median among complete methods in 21 cells. Packed E completed 94. Its 24,000-bit guard stopped the other 60. A crossover on a separate low-span family illustrates the role of numerical span. This old experiment informs our choice of implementation for nanosecond costs. We ran no new speed benchmark. For identical inputs, exact methods must return the same extrema, regardless of speed.

### Earlier evidence and hindsight

On the separate historical F04-D panel, a duration order faced a hash order. Nineteen of 22 cases agreed under the extreme assignments. Six of those agreements were withheld, including four incorrect signs. All four remained open after three truthful replies. One SAME reply restored each of the two correct guesses. The frozen policy certified 13, 15, 15 and 15 strict wins. With the labels known in advance, a separate minimum-certificate analysis found 19 reachable by three answers. This is a hindsight ceiling for the old panel. The coincident count of 19 agreements measures something else. Each single timing yielded two wrong agreements, and one of ten pairs linked to distinct issues had a wrong agreement [6]. We keep all these observations outside the new denominators.

## What would change the interpretation?

**Attribution.** The reference is the response to two isolated code reversions with later tests. One commit can change several behaviors. Two changes may address the same underlying defect. Disjoint signals and exact unions are strong filters on observed behavior, and do not certify the developers' causal diagnosis. The larger uncertainty set allows any number of blocks, even though the construction supplies two reference labels. An abstention can therefore arise from a world outside the two-block reference design. An evaluator who already knows the fault count would be asking a different question.

**Measurement.** A timed call omits setup and teardown while a coverage context includes them. The two measurements support distinct scheduling heuristics. Fixture reuse, incidental initialization, machine load, repeated patches, library versions and tie breaking can affect the outcome. The two individual timings perturb both QTF's order and the evaluation costs. They cannot identify which perturbation caused a difference. Reordering can also change cache state, verdicts or execution time. Our certificates condition on holding these fixed. We report no online CI improvement.

**Selection and dependence.** Requiring stable, separable effects excludes interactions and many difficult builds. Python packages with runnable tests are a restricted population. New projects reduce reuse of the development panel. Pairs within a project may still share code, tests and fixes. We report descriptive counts. There is no independence or simultaneous feasibility assumption across cases. An enclosing interval is insufficient for optimizing an arbitrary two-sided statistic over discrete mappings. No population test, significance claim or benchmark-level certificate is part of this study.

**Diagnosis.** All responses in this simulation are truthful and immediate. We did not measure availability, cost, latency or errors of human or automated triage. If a wrong answer removes the actual mapping, verification no longer protects that mapping. A contrary partition is a checkable objection to an inference under the stated model. It need not be the actual diagnosis.

## Related work and scope of the contribution

Coverage and duration heuristics and the midpoint score are established [1–3,7]. The LRTS metric code evaluates shared and unique bugs. Its QTF implementation uses last or average duration [3]. MFCI-Bench combines disjoint failures to study clustering in multi-fault builds [4]. Our question is whether a specific ranking can already be certified with a partial attribution. This requires a common mapping and a signed comparison. It does not require identifying every root cause. Weighted set partitioning and weighted coloring already offer closely related tools [5,6]. We reuse the previously derived algorithms. The contribution of this extension is the fixed coverage/time comparison on newly collected histories and a record of exactly which claims it supports.

The earlier duration/hash panel showed that both extreme assignments can be misleading. On the new primary comparison, all agreements were valid and certifiable. The projects and orders changed together. The data therefore cannot isolate which difference accounts for this contrast. A study that reports a winner can publish a checkable certificate, or give a contrary attribution and leave the winner open. Here the measurable benefit of asking questions was confined to two initially disputed cases in one project.

## Verification record

The input lock is Git commit 7db62f3. The initial verified tables are at 7f56f3e. The review archive contains the study protocol, a separate collection script, a data dictionary, diagnostics, rational scores and both endpoint partitions. Run **bash src/f05/reproduce.sh** at the archive root. The command checks the preceding manifests and current files and regenerates all seven tables above. The 576 verified states and 1,152 witnesses cover two separate panels, three timing settings and four budgets. They include carried states. These counts describe verification work only.

## References and source locators

1. G. Rothermel, R. H. Untch, C. Chu and M. J. Harrold. *Prioritizing Test Cases for Regression Testing*. IEEE Transactions on Software Engineering, 2001.
2. S. Elbaum, A. G. Malishevsky and G. Rothermel. *Incorporating Varying Test Costs and Fault Severities into Test Case Prioritization*. ICSE, 2001.
3. Cheng, Wang, Jabbarvand and Marinov. *Revisiting Test-Case Prioritization on Long-Running Test Suites*. ISSTA, 2024. [LRTS source](https://github.com/lrtsuser/LRTS/tree/2c1b68e9b1d4ec6c4f304869e36af2e3168da889).
4. L. Broide, A. Mordoch and R. Stern. *HyTri*. ASE, 2026, per [MFCI-Bench](https://github.com/LiorBroideBGU/MFCI-Bench/tree/9dced3597dfecd64b992c68791bb3b695e442eb7).
5. A. Björklund, T. Husfeldt and M. Koivisto. [Set Partitioning via Inclusion-Exclusion](https://doi.org/10.1137/070683933). SIAM Journal on Computing 39(2), 2009.
6. FAULTBOUND technical archive, revision 2c383635. F04D theory, F04E theory, prior-art audit and validation in the research directory. See F05_COLLISION_AUDIT.md for access grades and limits.
7. [FaultPronenessBasedTCP](https://github.com/mostafamahdieh/FaultPronenessBasedTCP/blob/372db59e77c2d0ea3918dedd186c6ff213c06911/prioritization/prioritization_core.py#L36-L97). Additional weighted coverage implementation, lines 36–97.
