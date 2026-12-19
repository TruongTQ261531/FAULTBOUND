import random
import unittest
from itertools import combinations
from f05 import analysis as a
from f05.adapter import checked, score, VerificationError
from f04b.core import midpoint


def partitions(ids):
    if not ids:
        yield ()
        return
    i, *other = ids
    for p in partitions(other):
        yield ((i,), *p)
        for j in range(len(p)):
            yield p[:j] + ((i, *p[j]),) + p[j + 1 :]


class Analysis(unittest.TestCase):
    def test_decisions(self):
        self.assertEqual(a.decision(1, 1, 1), "strict")
        self.assertEqual(a.decision(-2, -1, -1), "strict")
        self.assertEqual(a.decision(0, 0, 0), "tie")
        self.assertEqual(a.decision(0, 1, 1), "unresolved")
        self.assertEqual(a.decision(-1, 0, -1), "unresolved")
        self.assertEqual(a.decision(-3, 2, 1), "unresolved")
        self.assertEqual(a.decision(-3, -1, 1), "incorrect")
        self.assertEqual(a.decision(0, 0, 1), "incorrect")

    def test_accounting(self):
        observations = [
            dict(guess=g, truth=t, outcome=a.decision(l, h, t))
            for g, t, l, h in [
                (1, -1, -1, 1),
                (1, 1, -1, 1),
                (-1, 0, -1, 0),
                (-1, -1, -1, -1),
                (0, 0, 0, 0),
            ]
        ]
        self.assertEqual(
            a.agreement(observations),
            dict(
                agree=4, withheld=3, wrong_guess=2, correct_guess=1, wrong_against_tie=1
            ),
        )
        self.assertEqual(
            a.counted(observations), dict(strict=1, tie=1, unresolved=3, incorrect=0)
        )

    def test_gates(self):
        rs = [
            dict(project=str(i % 3), m=3 if i < 3 else 2, outcome="unresolved")
            for i in range(10)
        ]
        self.assertEqual(a.gate(rs), "PASS")
        self.assertEqual(a.gate(rs[:-1]), "BLOCKED_INPUT")
        self.assertEqual(a.gate([], False, ["witness"]), "FAIL_VERIFICATION")
        self.assertEqual(a.gate([]), "BLOCKED_INPUT")
        self.assertEqual(a.gate(rs, False), "BLOCKED_INPUT")
        self.assertEqual(a.gate([{**r, "project": "one"} for r in rs]), "BLOCKED_INPUT")
        self.assertEqual(a.gate([{**r, "m": 2} for r in rs]), "BLOCKED_INPUT")
        self.assertEqual(
            a.gate([dict(project="two", m=3, outcome="incorrect")]), "FAIL_VERIFICATION"
        )

    def test_additional(self):
        self.assertEqual(a.additional([[0], [0, 1], [2], [1, 2], []]), [1, 2, 3, 0, 4])
        self.assertEqual(a.additional([[], [], []]), [0, 1, 2])
        rand = random.Random(350)
        for _ in range(80):
            sets = [{i for i in range(16) if rand.randrange(4) == 0} for _ in range(14)]
            left = set(range(len(sets)))
            used = set()
            for chosen in a.additional(sets):
                if all(sets[k] <= used for k in left):
                    used.clear()
                self.assertEqual(
                    chosen, min(left, key=lambda k: (-len(sets[k] - used), k))
                )
                used |= sets[chosen]
                left.remove(chosen)
            self.assertFalse(left)

    def test_exact_against_worlds(self):
        rng = random.Random(3405)
        for m in range(2, 7):
            for i in range(10):
                cost = {k: rng.randrange(5) for k in range(m + 2)}
                cost[m + 1] = 4
                order = list(cost)
                rng.shuffle(order)
                first = order[:]
                rng.shuffle(order)
                second = order[:]
                x, D = midpoint(first, cost, range(m))
                y, _ = midpoint(second, cost, range(m))
                z = [rng.randrange(3) for _ in range(m)]
                pairs = list(combinations(range(m), 2))
                rng.shuffle(pairs)
                log = [
                    ((i, j), "SAME" if z[i] == z[j] else "DIFFERENT")
                    for i, j in pairs[:3]
                ]
                _, _, _, result, _ = checked(x, y, D, log)
                values = []
                for p in partitions(list(range(m))):
                    owners = {k: h for h, g in enumerate(p) for k in g}
                    if any(
                        (owners[i] == owners[j]) != (t == "SAME") for (i, j), t in log
                    ):
                        continue
                    v = a.direct(first, cost, owners) - a.direct(second, cost, owners)
                    self.assertEqual(v, score(x, y, D, p))
                    values.append(v)
                self.assertEqual(result[:2], (min(values), max(values)))

    def test_all_ties_and_stopping(self):
        r = dict(
            case="toy",
            project="toy",
            provenance="historical",
            ids=["a", "b", "c"],
            runs={},
        )
        for mode, failed in [("fixed", []), ("A", [0]), ("B", [1]), ("AB", [0, 1])]:
            r["runs"][mode] = [dict(ns=[1, 2, 3], fail=failed, order=[0, 1, 2])] * 2
        r.update(lines=[["foo", 1]], coverage=[[0], [0], []], trace_order=[0, 1, 2])
        a.verify_input(r)
        rows, trace = a.evaluate(r, [0, 1, 2], 0)
        self.assertEqual(
            [(x["outcome"], x["requests"]) for x in rows], [("tie", 0)] * 4
        )
        r["runs"]["AB"][0]["fail"] = [1]
        with self.assertRaises(VerificationError):
            a.verify_input(r)
