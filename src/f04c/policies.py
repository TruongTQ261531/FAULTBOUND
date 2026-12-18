"""Uniform-partition strict coverage oracle and paired, label-blind acquisition."""

from functools import lru_cache
from fractions import Fraction as F
import hashlib
import random
from f04b import core, policy, tree
from . import solver

POLICIES = ("leverage", "adaptive", "anchor", "uniform", "immediate", "optimal")


class Decision:
    def __init__(self, a, b, D):
        self.a, self.b, self.D = a, b, D
        self.world = tree.Tree(a, b)
        self.solve = lru_cache(None)(self._solve)
        self.verify = lru_cache(None)(self._verify)
        self.hull = lru_cache(None)(self._hull)

    def _solve(self, m, h, retired=frozenset()):
        t = self.world
        if any(m & c == m for c in (t.classes[0], t.classes[2])):
            return m.bit_count(), None
        if not h or m & t.classes[1] == m:
            return 0, None
        best = -1
        pair = None
        for e, x, y in t.choices(m):
            if e in retired:
                continue
            covered = (
                self.solve(x, h - 1, retired)[0] + self.solve(y, h - 1, retired)[0]
            )
            if covered > best:
                best, pair = covered, e
        return max(0, best), pair

    def _verify(self, groups, neg, cap):
        s = core.State(groups, neg)
        a, b = s.contract(self.a), s.contract(self.b)
        res = (
            core.bounds(a, b, self.D, neg, cap=cap)
            if cap
            else solver.bounds(a, b, self.D, neg)
        )
        return a, b, res

    def _hull(self, m):
        vals = [x for i, x in enumerate(self.world.s) if m >> i & 1]
        return min(vals) / self.D, max(vals) / self.D

    def trajectory(
        self, name, z, cost, pol, h, trial=0, regime="clean", cap=0, half=False
    ):
        rng = random.Random(f"40403|{name}|{trial}")
        t = self.world
        truth = tree.score(self.a, self.b, z) / self.D
        sign = (truth > 0) - (truth < 0)
        s = core.State.new(len(z))
        m = t.all
        paid = set()
        log = []
        flips = 0
        while True:
            a, b, res = self.verify(s.groups, s.neg, cap)
            if not cap and res[:2] != self.hull(m):
                raise ArithmeticError("oracle mismatch")
            prior = core.winner(*res[:2])
            if prior or len(log) == h or res[0] == res[1] == 0:
                break
            if pol in ("optimal", "immediate"):
                horizon = h - len(log) if pol == "optimal" else 1
                pair = self.solve(m, horizon, s.unavailable)[1]
                if pair is None and m & t.classes[1] == m:
                    break
            else:
                pair = policy.select(s, a, b, res, pol, rng)
            if pair is None:
                break
            if half and 2 * sum(cost[i] for i in paid.union(pair)) > sum(cost):
                break
            paid.update(pair)
            i, j = pair
            u = random.Random(f"pair|{name}|{trial}|{i}|{j}").random()
            if regime == "missing" and u < 0.25:
                answer = "UNKNOWN"
            else:
                flip = regime == "flip" and u < 0.1
                flips += flip
                same = (z[i] == z[j]) ^ flip
                answer = "SAME" if same else "DIFFERENT"
                m = m & t.masks[pair] if same else m & ~t.masks[pair]
            log.append(f"{i}{j}{answer[0]}")
            s = s.step(pair, answer)
        lo, hi = self.verify(s.groups, s.neg, 0)[2][:2]
        if (lo, hi) != self.hull(m):
            raise ArithmeticError("final hull")
        winner = core.winner(lo, hi)
        if not flips and winner and winner != sign:
            raise ArithmeticError("false clean certificate")
        return dict(
            case=name,
            policy=pol,
            budget=h,
            regime=regime,
            trial=trial,
            cap=cap,
            half=int(half),
            truth=str(truth),
            lo=str(lo),
            hi=str(hi),
            before=prior,
            direction=winner,
            correct=int(winner != 0 and winner == sign),
            false=int(winner != 0 and winner != sign),
            abstain=int(not winner),
            queries=len(log),
            unknown=sum(x.endswith("U") for x in log),
            flips=flips,
            cost_ns=sum(cost[i] for i in paid) / 2,
            regret=float(max(F(0), -truth if lo + hi >= 0 else truth)),
            bound=float(min(max(F(0), -lo), max(F(0), hi))),
            log=" ".join(log),
        )
