"""Sufficient sign certificates for an empty transcript. Never supplies interval endpoints."""


def screen(a, b):
    if not a or len(a) != len(b):
        raise ValueError("expected nonempty aligned failure coordinates")
    if all(x == y for x, y in zip(a, b)):
        return "proved_tie"
    if min(a) < min(b) and all(x <= y for x, y in zip(a, b)):
        return "A"
    if min(b) < min(a) and all(y <= x for x, y in zip(a, b)):
        return "B"
    return "defer"
