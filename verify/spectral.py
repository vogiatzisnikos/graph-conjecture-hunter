"""Exact characteristic polynomials and certified real root isolation.

Pipeline: integer matrix -> characteristic polynomial over Z (FLINT, exact)
-> Arb root isolation (python-flint ``fmpz_poly.complex_roots``). Each returned
ball provably contains exactly one distinct root. Multiplicities come from the
squarefree factorisation. Arb returns real roots of an integer polynomial with
an *exactly* zero imaginary part, which we require, because all matrices here
are symmetric.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from flint import arb, ctx, fmpq, fmpz_mat, fmpz_poly


class PrecisionError(ArithmeticError):
    """The requested precision is too low to certify a needed fact; retry higher."""


class NotRealRootedError(ArithmeticError):
    """A polynomial that must be real-rooted produced a non-real root (a bug, never data)."""


@dataclass(frozen=True)
class RealRoot:
    ball: arb
    multiplicity: int


def charpoly(matrix: list[list[int]]) -> fmpz_poly:
    """Characteristic polynomial det(xI - M) over Z."""
    if not matrix:
        return fmpz_poly([1])
    return fmpz_mat(matrix).charpoly()


def arb_to_fraction_bounds(x: arb) -> tuple[Fraction, Fraction]:
    """Exact rational endpoints ``(mid - rad, mid + rad)`` of a ball."""
    mm, me = x.mid().man_exp()
    rm, re_ = x.rad().man_exp()
    mid = Fraction(int(mm)) * (Fraction(2) ** int(me))
    rad = Fraction(int(rm)) * (Fraction(2) ** int(re_))
    return mid - rad, mid + rad


def _mid(x: arb) -> Fraction:
    lo, hi = arb_to_fraction_bounds(x)
    return (lo + hi) / 2


def real_roots(poly: fmpz_poly, prec: int) -> list[RealRoot]:
    """Distinct real roots in certified ascending order, with multiplicities.

    Raises ``PrecisionError`` if the order of two neighbouring balls cannot be
    certified at ``prec`` bits.
    """
    with ctx.workprec(prec):
        raw = poly.complex_roots()
    roots: list[RealRoot] = []
    for c, mult in raw:
        if not c.imag.is_zero():
            raise NotRealRootedError(f"non-real root {c} of a polynomial that must be real-rooted")
        roots.append(RealRoot(c.real, int(mult)))
    roots.sort(key=lambda r: _mid(r.ball))
    for a, b in zip(roots, roots[1:]):
        if not a.ball < b.ball:
            raise PrecisionError("ordering of neighbouring roots not certified")
    if sum(r.multiplicity for r in roots) != poly.degree():
        raise NotRealRootedError("multiplicities do not add up to the degree")
    return roots


def expand(roots: list[RealRoot]) -> list[arb]:
    """Roots repeated according to multiplicity, ascending."""
    out: list[arb] = []
    for r in roots:
        out.extend([r.ball] * r.multiplicity)
    return out


def is_root(poly: fmpz_poly, value: Fraction) -> bool:
    """Exact test whether a rational number is a root."""
    return poly(fmpq(value.numerator, value.denominator)) == 0


def roots_json(roots: list[RealRoot]) -> list[dict]:
    return [{"ball": r.ball.str(25, radius=True), "multiplicity": r.multiplicity} for r in roots]
