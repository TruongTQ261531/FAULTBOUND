# F04-E | What base two actually buys

**Theorem.** On explicitly listed complete schedules with a supplied cover of size k and t distinct neighborhoods outside the cover after contracting SAME, both APFD endpoints and attaining partitions can be computed in `O*(2^(k+t))` bit time. The same upper bound holds for APFDc with polynomially bounded total integer duration, and more generally under the polynomial grid-span condition below. `O*` hides factors polynomial in the explicit input length. Arbitrary binary durations do not satisfy this condition in general. We retain D's deterministic `O*(3^(k+t))` upper bound in that case, without a claim of optimality.

## 1. Model and threshold

For one or more aligned failures, a world is one common partition into disjoint nonempty equally weighted detected faults. Under A and B let a and b be one-based positions for APFD (D=N tests) or twice serial midpoint times for APFDc (D=twice total duration). Passes count. Costs are fixed by test ID, nonnegative integers, with D positive. The midpoint map is nondecreasing even at zero costs. Subtracting the two areas cancels the common correction, giving

    Δ(P) = V(P)/(D |P|),       V(P) = Σ_{S in P} (min_S b − min_S a).

First detectors can differ across orders. Contract SAME by separate minima and project DIFFERENT to undirected edges. An internal edge contradicts the transcript. UNKNOWN imposes no restriction. Every proper color-class partition expands to a feasible original partition with the same V and block count, and conversely. The verification theorem assumes correct answers and this partition model.

With n contracted vertices, in coordinate units use integer p and positive integer q. Set w(S)=q(min_S b−min_S a)−p for nonempty independent sets. The sign of max Σ w(S) compares the upper endpoint with p/(qD), including equality. Swap coordinates and negate for the lower bound. A positive lower or negative upper endpoint certifies a strict winner. A zero endpoint is insufficient for that strict test.

## 2. Reduction to labelled slots

Use [D's anchor construction](F04D_THEORY.md). Outside the cover, vertices are mutually independent. Let g_i=max(0,w({i})). Scan outsiders in increasing b, breaking ties by decreasing degree and then increasing ID. For each zero-gain vertex i either designate an earlier anchor j with N(i)⊆N(j), or promote i. Distinct anchors have distinct neighborhoods. Thus C, the cover plus s anchors, has h=k+s≤k+t. The remaining set R includes positive-gain vertices. If h=0 every gain is positive, and singletons attain the upper bound by the pure-outside argument below.

Take G₀=Σ_{i in R} g_i. Use h bare slots and one labelled slot per i in R. Thus L=h+|R|=n before optional pruning. Empty choices score zero everywhere. On nonempty core subsets S set

    f_bare(S) = w(S)
    f_i(S)    = w(S ∪ {i}) − g_i.

Require independence of the evaluated set. Choose pairwise disjoint subsets covering C. Each donor slot can be used only once.

**Forward.** In each block meeting C keep its core and, only if necessary, an outsider attaining its a minimum. Releasing the others cannot decrease its b minimum. In a pure outside block choose an a-minimizer i. The block contributes at most w({i})≤g_i. All other released gains are nonnegative. Charging each used donor exactly once leaves a labelled solution plus G₀ worth at least the original score.

**Backward.** Attach the chosen donors, form singleton blocks for unused positive gains and append each remaining vertex to its permanent destination. That block misses N(j), hence N(i), and all added outsiders are mutually compatible. Its b minimum cannot fall and its a minimum cannot rise. This expansion is worth at least the surrogate plus G₀. The two inequalities imply equality of optima and exact witness recovery. Restoring every discarded vertex is essential for ratios.

Let B≥1 bound the absolute feasible slot scores. For the unrestricted table interface of Björklund, Husfeldt and Koivisto (BHK), enter −(2h+1)B on forbidden choices. At most h parts can be nonempty. A forbidden choice gives at most −(h+2)B, below the bare-singleton lower bound −hB. Empty slots remain zero. A common translation on **all** values including empties is safe because L is fixed. A per-used-block translation can change the answer.

[Source audit](F04E_PRIOR_ART.md) verifies BHK §§3.3–3.4, Theorem 4. With M=(2h+1)B its bound is `O*(2^h L² M)`, constructive with the conditioning detail there. Tabulation and decoding cost 2^h times polynomial factors. The submitted Python checker uses explicit submasks and sparse polynomial products, which alone cannot establish that time. The next construction gives a separate proof and executable algorithm.

## 3. Removing the rank dimension by charging deletions

Slot domains are hereditary and include the empty set. For each core vertex v define

    λ_v = max_{slot j, feasible S containing v} [f_j(S) − f_j(S minus v)]
    loss_j(S) = Σ_{v in S} λ_v − f_j(S).

The bare singleton makes the maximum well defined. Charges may be negative. Loss is zero at empty and nondecreasing by inclusion, by the defining inequality on each deletion. This is the componentwise least modular charge with that property. On a disjoint partition the total translation is constant. On a cover in which some vertices occur more than once, delete their extra occurrences. Domains stay feasible and loss cannot increase. Thus **minimum loss over possibly overlapping covers equals minimum loss over disjoint partitions**, for any group of slots and any target mask. Unshifted signed maximization has no such rule. On a=(1,2,3), b=(3,2,1) without conflicts, taking the whole set and two copies of {0} scores 4. The best partition scores 1.

A complete bare-singleton solution bounds optimum loss by

    C₀ = Σ_v (λ_v − w({v})) ≤ 3hB.

All summands in any partial solution are nonnegative. Discard losses above C₀ and divide remaining losses and cap by their common gcd (use 1 for all zeros). The cap is divisible since the singleton losses survive. Let c be the reduced cap. If c=0, feasibility alone suffices. The reduction uses fixed original charges through every merge.

**Local certificates.** For a slot with fixed optional donor, if S minus v is nonempty, choose a core member j minimizing b there. Replacing S minus v by {j} while retaining the fixed donor preserves the previous b minimum and weakly increases the previous a minimum. The marginal of adding v is q times the positive a drop minus q times the positive b drop. It cannot decrease under this replacement. Both p and the donor offset cancel. For S={v}, evaluate directly against the empty score. Consequently masks of sizes one and two determine every λ exactly, even in a donor slot.

Similarly, the gain from assigning i to nonempty S over bare S is q times the a drop minus q times the b drop minus g_i. A compatible b-minimizing singleton in S attains at least that gain. A slot can improve some block iff it improves some compatible singleton. A slot failing this test can always be replaced by an unused bare slot. There are at most h nonempty blocks. This is a local usefulness test, not a guarantee of being used by a global optimum. Never drop individual nonprofitable submasks before forming charges. The implementation also offers D's independent per-type matching reduction with its fixed-matrix exchange proof. Neither pruning rule is needed for correctness of the all-slot algorithm.

## 4. Packed union products and bit cost

At each binary merge let F,G give minimal losses for their exact target unions, infinity if infeasible or above c. For each mask use a single base-β monomial β^F or zero for infinity, with β=2^(2h+1). Compute the subset zeta transforms, multiply entries and invert by subset Möbius subtraction modulo β^(c+1). A pair A,B contributes to the product at every superset of A∪B. Inversion leaves it only at A∪B by the binomial identity. At most 4^h ordered pairs contribute, so no coefficient carries. The low nonzero digit gives the minimum loss. Zero means no feasible solution within cap. Bit truncation at the product and after inversion is exact modular arithmetic. Re-encoding only the minimum after a merge avoids propagating witness multiplicities. A parity bit alone could erase two optimal summands.

Pad identical optional bare slots up to the next power of two and square their table repeatedly. At most h can appear in a disjoint solution. Merge with the remaining optional slots in a balanced tree. For reconstruction at a target T, scan S⊆T for a disjoint split attaining the stored minimum. The deletion proof applied to the two child covers ensures such a split exists. Descend only through nonempty targets. At a leaf assign that slot. Duplicated bare subtrees represent distinct copies. Total recovery visits at most O(L) nodes with at most 2^h trials each. Finally apply the backward expansion and verify membership, conflicts and original objective.

Let P=(2h+1)(c+1). Transform entries, raw products and intermediate inversion values need O(P+h) bits up to constants. With integer multiplication cost M_int, an upper bound for the merge work is O(L 2^h [h(P+h)+M_int(P+h)]) bit operations up to indexing factors. Even schoolbook multiplication is enough for the theorem. Tables and local slot generation cost O(L 2^h poly(input length)) bit operations. O(L 2^h) stored loss entries and O(2^h) temporary packed integers suffice, plus reconstruction. Numerical span matters exponentially in its bit length. This is a separate implementation of the base-two consequence, without claiming BHK's precise polynomial factors or a new general transform.

## 5. From one threshold to the entire interval

Start at zero and replace p/q by V(P)/|P| for a maximizer, stopping at zero residual. The objective is the envelope of lines V−k' x with 1≤k'≤n. After at most one downward step, each nonterminal step increases x to the active line's root. A line strictly better there had no larger value at the preceding threshold. Its slope must be strictly greater, hence its block count smaller. At most n+2 calls per direction suffice. The two orientations may promote different anchors. At each iteration re-evaluate the **original** numerator and count. Recover endpoints before normalization, then divide by D.

For APFD, 1≤a,b≤N, |p|≤nN and 1≤q≤n along these calls. B=4nN+1 is sufficient even after subtracting gains. Replace N with twice total work for integer APFDc. The input explicitly lists tests. Polynomially bounded work gives polynomial B, proving the stated base-two result by either route. Shifts, products, counters and witness output add only polynomial bit factors in that regime.

## 6. Exact order compression and its limit

[Grid normalization](../../src/f04e/grid.py) takes separate minima x,y and divides all within-order differences by their joint gcd g (1 if all zero). Write a=x+gA, b=y+gB' and R=max(A,B') over all coordinates. Replace threshold by z=(p/q−(y−x))/g. Each original threshold value becomes qg times V'−z|P|. Compare all such lines, including the zero line. Every crossing of nonparallel lines is a rational with denominator at most n and absolute value at most 2nR. Clamp outside ±(2nR+1). If the reduced denominator exceeds n, compute the largest lower and smallest upper neighbors by taking floors and ceilings of dz for each 1≤d≤n and dividing by d. Their mediant lies strictly inside the same open cell with denominator at most 2n. Exact breakpoints are retained. All ties, signs and maximizing partitions are preserved. The score itself must be recomputed on original data.

In particular the new integer threshold numerator has magnitude at most 2n(2nR+1). A feasible unadjusted block has magnitude at most 2nR + 2n(2nR+1), and allowing a donor charge at most doubles this bound. Compression and final evaluation use polynomially many bit operations on the original integers. The anchor choices can change after compression, but every compressed instance uses the same conflict graph and hence the same bound k+t. Use the compressed kernel at each step of the original fractional loop. Order preservation selects an original maximizer at each step, giving the same iteration bound.

This gives a sufficient condition for `O*(2^(k+t))` even for very long binary costs and thresholds whenever R is polynomial in input length. It covers common scales or a huge shared leading pass with small residual spans. It does not make arbitrary APFDc polynomial in numerical range. For example two orders swapping a unit failure and a failure of cost 2^b, followed by a unit failure, generate midpoint gaps 2^b+1 and 2. The common gcd is 1 and the span grows exponentially. This is a limitation of the bound, not a lower bound on every algorithm. Use D's exact bit-polynomial-per-state recurrence as a fallback. See [experiments](F04E_VALIDATION.md) for explicit guard exits. The test grid did not show a coverage improvement from normalization.
