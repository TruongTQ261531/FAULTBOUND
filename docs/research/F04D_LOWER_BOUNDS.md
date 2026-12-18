# Why single-exponential cover dependence fails under ETH

## Statement

For variable k the strict upper-sign question U>0 on complete serial unit-cost schedules with purely DIFFERENT evidence has no algorithm running in 2^{o(k log(k+2))} times a polynomial in the explicit input size, **assuming the Exponential Time Hypothesis**. Here k can be minimum vertex-cover size or the size of a supplied cover. The weak question U≥0 has the same bound. Consequently so do exact sign verification in the opposite direction, complete intervals and exact threshold optimization. The F04-C upper bound matches this exponent up to constant factors. This is an asymptotic result, not an unconditional lower bound or a necessity to enumerate Bell(k) objects.

We use ETH in the form that 3-CNF satisfiability on N variables has no 2^{o(N)} poly(input size) algorithm. We derive the entire reduction to avoid relying on an unverified citation about coloring. The palette technique and the lower-bound method are standard ideas and may already appear in stronger general forms.

## 1. Pack truth assignments

Assume N≥4, remove duplicate clauses and handle empty clauses directly. Put l=floor(log₂ N / 2), d=2^l, g=ceil(N/l). Group variables into g consecutive chunks of l bits, padding unused positions arbitrarily. A chunk value is an integer in [0,d). Number the positions of literals within clauses by 0,1,2.

Create a clique of L=3d pins, divided into three palettes of d pins. Under an L-color budget each color can be identified by its pin, up to permutation. For every chunk j create three vertices x(j,s) for s=0,1,2. Connect each to all pins except those in palette s. They have no edges between themselves. Thus each chooses the encoding of a chunk value in its own palette. All vertices described so far form a cover X of size K=3g+3d for the construction below.

## 2. Forbid a tuple with just one independent outsider

Take one variable vertex in each of some distinct slots and specify an undesired vector of values. Add a new vertex adjacent to the specified vertices and to **all pins except the corresponding value pin in each of their slots**. This vertex can be colored within L colors iff at least one selected variable differs from the undesired value. Indeed the unblocked pins are its only possible colors. At a mismatch the corresponding color is free, as no other selected variable can use that palette. All such testers are mutually nonadjacent.

For each chunk compare slot 0 separately with slots 1 and 2. Forbid every unequal pair of values. The three copies must now agree. For a clause of length j∈{1,2,3}, use the chunk containing each literal in that literal's own slot. Forbid all j-tuples of chunk values making all corresponding literals false. This handles repeated variables, repeated chunks and tautologies, since tuples that violate copy consistency are unreachable. Different slots are essential. Reusing one palette can let a different variable occupy the supposedly free color.

A satisfying assignment colors the pins, gives all copies their corresponding chunk values and leaves a color for every tester. Conversely any L-coloring decodes one consistent assignment that avoids all forbidden tuples and hence satisfies every clause. This proves χ(G)≤L iff the formula is satisfiable. The tester count is at most 2gd(d−1)+M d³ for M clauses. Each tester has at most L+3 edges. This is polynomial, including explicit forbidden edges. No sparse-formula assumption is needed.

## 3. Transfer to actual TCP schedules at zero threshold

Add one universal failing vertex s adjacent to all G vertices. Introduce t+1 distinct passing tests. With V=|G| use the same order of G failures in both schedules.

    A = pass₀, G, s, pass₁, …, pass_t
    B = G, pass₀, …, pass_t, s

All costs are one. D=V+t+2 for APFD. Every graph vertex has b=a−1, so every nonempty block of G contributes −1 irrespective of its members. Vertex s must be alone and contributes t. With c independent blocks of G the signed numerator is t−c and the normalized advantage is

    (t−c) / (D(c+1)).

It decreases strictly with c for t≥0. Hence H(0)=t−χ(G), U=(t−χ(G))/(D(χ(G)+1)). Unit-cost APFDc doubles both numerator and D and gives the identical difference. Choose **t=L+1** for U>0 and **t=L** for U≥0. This avoids the nonzero threshold required by the earlier F04-B special failure construction. Excluding a strict possibility is its Boolean complement. Swapping schedules gives the symmetric comparisons. All vertices may stand alone, so evidence is consistent even on unsatisfiable inputs. A coloring or partition is a polynomial certificate. The existential sign problems are also NP-complete by the same construction.

## 4. Parameter accounting

Supply X plus s. Its size is K+1=O(N/log N) since d≤√N. An algorithm with the stated subexponential exponent would therefore decide 3-SAT in 2^{o(N)} poly(input size). This holds for a possibly smaller optimum parameter by taking a running-time envelope. Even an algorithm needing a minimum cover can be supplied one in 2^{O(K)} poly time by branching on the two endpoints of each uncovered edge and testing budgets in increasing order.

The same upper bound on the parameter holds for maximum matching size (every matching consumes distinct cover vertices), twin-cover size (a vertex cover suffices), and treewidth and pathwidth (use bags X plus s plus one remaining vertex, in a path). The explicit decomposition is available. For width, a hypothetical algorithm taking such a decomposition with the stated dependence also contradicts ETH. This does not give a matching width-only upper bound. Conversely the endpoints of a maximal matching are a cover with at most twice the maximum matching size, giving a corresponding 2^{O(ν log(ν+2))} upper bound for matching number ν. The reduction introduces polynomially many neighborhood types and conflict endpoints. It cannot establish this lower bound in those parameters. There is no SETH base claim. Removing polynomial factors or identifying the exact coefficient would require more.

## 5. Representation and information limits

Here is a distinct, unconditional obstruction. For even k partition k independent cover vertices into pairs. Give every vertex equal coordinates and p=q=1. Every such prefix has k/2 blocks, equal weights and the same minima. For each candidate pairing Q create one independent tester per pair, adjacent to every cover vertex **except** the two in that pair. A fixed prefix pairing P extends without any new blocks iff P=Q. Indeed every tester must find a whole block inside its allowed pair. Thus the Boolean completion matrix on pairings is the identity, rank (k−1)!! over every field, which is 2^{Θ(k log k)}. For a concrete four-vertex pair of prefixes one tester adjacent to 0 and 1 costs nothing extra on 01|23 but needs a third block on 02|13. This refutes a state key containing covered mask, minima and number of blocks, even with canonical tied weights. A family restricted to retaining prefix pairings for all continuations must keep them all. This rank statement concerns this specified completion predicate, not arbitrary algorithms, arbitrary low-rank encodings or the communication complexity of all decisions.

The matching support theorem only protects a fixed matrix under row deletion. Distinct future neighborhood tests are column eligibility changes. Neither the assignment exchange nor a low-rank connectivity predicate repairs the identity submatrix. The two-column changing-threshold example from [F04-C](F04C_MATCHING_THEOREM.md) still applies.

For an evidence lower bound independent of runtime, recall the [F04-B family](F04B_THEORY.md). With m−1 ordinary failures in slots 1 through m−1 of A and 3 through m+1 of B, and the remaining failure at 2m−2 in A and 1 in B, singleton advantage has numerator 1. Merging any ordinary pair gives −1 and changes exactly that pair's answer. Thus on the all-negative path each ordinary pair must be asked for guaranteed strict identification. Even ignoring the sign model, disjoint certification with at most e adversarial corruptions would require more than 2e differing observations between opposite worlds on their shared path. With one query per original pair and e≥1 the above worlds are indistinguishable in the worst case. One lie on their unique differing pair suffices. Abstention is intrinsic under that promise without independent evidence.

## Checks and failed routes

The [implemented reduction](../../src/f04d/reduction.py) is tested by boolean enumeration versus a separate CP-SAT coloring model (100 seeded formulas, 69 unsatisfiable and 31 satisfiable). Independently, every labelled graph through five vertices is checked at t=2,3 against enumerated χ, constructed schedules and both threshold and interval code. These two tests isolate gadget and score errors. See [receipt](../../results/F04_D/tests.txt). Directly encoding one variable per vertex proves only a linear-exponent obstruction. A separate clause vertex placed in the cover would also ruin the grouping bound. The single independent tester and disjoint palettes avoid both losses. None of these tests proves ETH or priority.
