"""Exact (integer) precondition checks."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

from verify.graph import Graph


@dataclass(frozen=True)
class PreconditionResult:
    name: str
    arg: int | None
    ok: bool
    details: dict = field(default_factory=dict)


def _connected(g: Graph, arg) -> tuple[bool, dict]:
    return g.is_connected(), {"n": g.n}


def _tree(g: Graph, arg) -> tuple[bool, dict]:
    return g.is_tree(), {"n": g.n, "m": g.m, "connected": g.is_connected()}


def _n_min(g: Graph, arg) -> tuple[bool, dict]:
    if arg is None:
        raise ValueError("n_min needs an argument")
    return g.n >= arg, {"n": g.n, "n_min": arg}


def odd_even_distance_sums(g: Graph, include_self: bool = True) -> tuple[int, int]:
    """(sum_v Od(v), sum_v Ev(v)) over reachable ordered pairs (u, v).

    ``include_self``: whether v itself (distance 0, even) counts in Ev(v).
    """
    odd = even = 0
    for s, row in enumerate(g.distances):
        for t, d in enumerate(row):
            if d is None or (s == t and not include_self):
                continue
            if d % 2:
                odd += 1
            else:
                even += 1
    return odd, even


def _odd_le_even(g: Graph, arg) -> tuple[bool, dict]:
    if arg not in (0, 1):
        raise ValueError("odd_le_even_distance_sum needs arg 1 (E(v) includes v) or 0 (excludes v)")
    odd, even = odd_even_distance_sums(g, include_self=bool(arg))
    return odd <= even, {
        "sum_odd_D": odd,
        "sum_even_E": even,
        "convention": ("E(v) includes v itself (distance 0 is even)" if arg else "E(v) excludes v itself")
        + "; only reachable pairs counted",
    }


CHECKS: dict[str, Callable[[Graph, int | None], tuple[bool, dict]]] = {
    "connected": _connected,
    "tree": _tree,
    "n_min": _n_min,
    "odd_le_even_distance_sum": _odd_le_even,
}


def check(g: Graph, name: str, arg: int | None) -> PreconditionResult:
    try:
        fn = CHECKS[name]
    except KeyError:
        raise KeyError(f"unknown precondition {name!r}; known: {sorted(CHECKS)}") from None
    ok, details = fn(g, arg)
    return PreconditionResult(name, arg, bool(ok), details)
