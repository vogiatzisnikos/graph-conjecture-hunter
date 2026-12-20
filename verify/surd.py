"""Exact arithmetic for sums of rational multiples of square roots of integers.

Every such number has a unique canonical form ``sum_s a_s * sqrt(s)`` with
distinct squarefree integers ``s >= 1`` and nonzero rationals ``a_s``, because
square roots of distinct squarefree integers are linearly independent over Q.
Two surds are equal iff their canonical forms are equal. This lets the verifier
certify *exact* equality (margin exactly 0) for degree-based quantities such as
the Randić index, where interval arithmetic alone can only ever say "undecided".
"""

from __future__ import annotations

from fractions import Fraction

from flint import arb, ctx, fmpq


def _squarefree_split(k: int) -> tuple[int, int]:
    """k = r^2 * s with s squarefree; returns (r, s). k >= 1."""
    if k < 1:
        raise ValueError("needs k >= 1")
    r, s, p = 1, 1, 2
    while p * p <= k:
        e = 0
        while k % p == 0:
            k //= p
            e += 1
        r *= p ** (e // 2)
        if e % 2:
            s *= p
        p += 1
    return r, s * k


class Surd:
    """Canonical ``sum_s a_s sqrt(s)``; immutable."""

    __slots__ = ("_terms",)

    def __init__(self, terms: dict[int, Fraction] | None = None):
        self._terms = {s: Fraction(a) for s, a in (terms or {}).items() if a != 0}

    @staticmethod
    def sqrt(q: Fraction | int) -> "Surd":
        """sqrt(q) for a rational q >= 0."""
        q = Fraction(q)
        if q < 0:
            raise ValueError("sqrt of a negative rational")
        if q == 0:
            return Surd()
        # sqrt(p/d) = sqrt(p*d) / d
        r, s = _squarefree_split(q.numerator * q.denominator)
        return Surd({s: Fraction(r, q.denominator)})

    def __add__(self, other: "Surd") -> "Surd":
        terms = dict(self._terms)
        for s, a in other._terms.items():
            terms[s] = terms.get(s, Fraction(0)) + a
        return Surd(terms)

    def scale(self, c: Fraction | int) -> "Surd":
        return Surd({s: a * Fraction(c) for s, a in self._terms.items()})

    def key(self) -> tuple:
        """Hashable canonical form; equal keys <=> equal numbers."""
        return tuple(sorted((s, a.numerator, a.denominator) for s, a in self._terms.items()))

    def ball(self, prec: int) -> arb:
        with ctx.workprec(prec):
            total = arb(0)
            for s, a in self._terms.items():
                total += arb(fmpq(a.numerator, a.denominator)) * arb(s).sqrt()
            return total

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Surd) and self.key() == other.key()

    def __hash__(self) -> int:
        return hash(self.key())

    def __repr__(self) -> str:
        if not self._terms:
            return "0"
        return " + ".join(f"{a}*sqrt({s})" if s != 1 else f"{a}" for s, a in sorted(self._terms.items()))
