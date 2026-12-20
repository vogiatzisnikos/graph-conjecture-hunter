"""Exact invariant registry for the verifier.

Every invariant returns a ``Value`` holding a certified Arb enclosure at the
requested precision. Exact data (integer characteristic polynomials) is
computed once per graph and cached in ``Context``. Root isolation is redone
per precision.

Independent of ``search/invariants.py`` by design (project rule 4).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction
from math import lcm
from typing import Callable

from flint import arb, ctx, fmpq, fmpz_poly

from verify import spectral
from verify.graph import Graph, path_graph
from verify.surd import Surd


@dataclass
class Value:
    ball: arb
    # Exact identity of the quantity, if known. Keys of the form ("exact_value", ...) denote the
    # number itself (equal keys => equal numbers, whatever the invariant). Other keys identify
    # the data a value is a function of (see verify/evaluate.py).
    key: tuple | None = None
    detail: dict = field(default_factory=dict)


class Context:
    """Per-graph cache of exact data."""

    def __init__(self, graph: Graph):
        self.graph = graph
        self._polys: dict[str, fmpz_poly] = {}
        self._gravity: tuple[list[list[int]], int] | None = None

    def poly(self, kind: str) -> fmpz_poly:
        if kind not in self._polys:
            if kind == "adjacency":
                mat = self.graph.adjacency_matrix()
            elif kind == "laplacian":
                mat = self.graph.laplacian_matrix()
            elif kind == "gravity_scaled":
                mat = self.gravity_scaled()[0]
            else:
                raise KeyError(kind)
            self._polys[kind] = spectral.charpoly(mat)
        return self._polys[kind]

    def gravity_scaled(self) -> tuple[list[list[int]], int]:
        """Integer matrix M and integer K > 0 with Gr = M / K exactly.

        Gr(u,v) = 0 if u = v or u, v are disconnected, else deg(u) deg(v) / ((n-1) d(u,v))
        ("Written on the Wall", p. 52). With L = lcm of all finite distances:
        M(u,v) = deg(u) deg(v) (L / d(u,v)),  K = (n-1) L.
        """
        if self._gravity is None:
            g = self.graph
            if g.n < 2:
                raise ValueError("gravity matrix needs n >= 2")
            dist = g.distances
            finite = {d for row in dist for d in row if d}
            big_l = lcm(*finite) if finite else 1
            deg = g.degrees
            mat = [[0] * g.n for _ in range(g.n)]
            for u in range(g.n):
                for v in range(g.n):
                    d = dist[u][v]
                    if u != v and d:
                        mat[u][v] = deg[u] * deg[v] * (big_l // d)
            self._gravity = (mat, (g.n - 1) * big_l)
        return self._gravity


def _poly_detail(poly: fmpz_poly, roots: list[spectral.RealRoot]) -> dict:
    return {
        "charpoly_coeffs_low_to_high": [str(c) for c in poly.coeffs()],
        "distinct_roots": spectral.roots_json(roots),
    }


# --------------------------------------------------------------------------- #
# Invariants
# --------------------------------------------------------------------------- #


def laplacian_energy(c: Context, prec: int) -> Value:
    """LE(G) = sum_i |mu_i - 2m/n| (Gutman & Zhou 2006; Radenković & Gutman 2007, eq. (2))."""
    g = c.graph
    poly = c.poly("laplacian")
    roots = spectral.real_roots(poly, prec)
    dbar = Fraction(2 * g.m, g.n)
    dbar_is_root = spectral.is_root(poly, dbar)
    with ctx.workprec(prec):
        dbar_ball = arb(fmpq(dbar.numerator, dbar.denominator))
        total = arb(0)
        hits = 0
        for r in roots:
            # 2m/n is an exact root: its isolating ball necessarily overlaps dbar_ball. If exactly
            # one ball overlaps, that ball's root *is* 2m/n and contributes exactly 0.
            if dbar_is_root and r.ball.overlaps(dbar_ball):
                hits += 1
                continue
            total += r.multiplicity * abs(r.ball - dbar_ball)
    if dbar_is_root and hits != 1:
        raise spectral.PrecisionError("could not attribute the exact root 2m/n to a unique ball")
    return Value(
        ball=total,
        key=("laplacian_spectrum", tuple(int(x) for x in poly.coeffs())),
        detail={
            "average_degree": f"{dbar.numerator}/{dbar.denominator}",
            "average_degree_is_eigenvalue": dbar_is_root,
            "laplacian": _poly_detail(poly, roots),
        },
    )


_PATH_CONTEXTS: dict[int, Context] = {}


def laplacian_energy_path(c: Context, prec: int) -> Value:
    """LE(P_n) for n = number of vertices of the graph under test."""
    n = c.graph.n
    if n not in _PATH_CONTEXTS:
        _PATH_CONTEXTS[n] = Context(path_graph(n))
    v = laplacian_energy(_PATH_CONTEXTS[n], prec)
    v.detail = {"path_n": n, **v.detail}
    return v


def _adjacency_roots(c: Context, prec: int) -> tuple[fmpz_poly, list[spectral.RealRoot]]:
    poly = c.poly("adjacency")
    return poly, spectral.real_roots(poly, prec)


def adjacency_second_smallest_mult(c: Context, prec: int) -> Value:
    """lambda_{n-1}: second entry of the ascending adjacency spectrum WITH multiplicity."""
    if c.graph.n < 2:
        raise ValueError("needs n >= 2")
    poly, roots = _adjacency_roots(c, prec)
    return Value(ball=spectral.expand(roots)[1], detail={"adjacency": _poly_detail(poly, roots)})


def adjacency_second_smallest_distinct(c: Context, prec: int) -> Value:
    """Second smallest DISTINCT adjacency eigenvalue."""
    poly, roots = _adjacency_roots(c, prec)
    if len(roots) < 2:
        raise ValueError("graph has fewer than two distinct adjacency eigenvalues")
    return Value(ball=roots[1].ball, detail={"adjacency": _poly_detail(poly, roots)})


def gravity_eigen_range(c: Context, prec: int) -> Value:
    """max - min of the eigenvalues of the gravity matrix (usual range)."""
    _, scale = c.gravity_scaled()
    poly = c.poly("gravity_scaled")
    roots = spectral.real_roots(poly, prec)
    with ctx.workprec(prec):
        rng = (roots[-1].ball - roots[0].ball) / scale
    return Value(
        ball=rng,
        detail={
            "gravity_scale_K": scale,
            "note": "eigenvalues of Gr = eigenvalues of integer matrix M divided by K",
            "scaled_gravity": _poly_detail(poly, roots),
        },
    )


# --------------------------------------------------------------------------- #
# Degree-based and vector-statistic invariants (Graffiti 129, 143, 698)
#
# Definitions follow Aouchiche & Hansen, LAA 432 (2010), p. 2319, which formalises the
# "Written on the Wall" wording: the length ||Vec|| of a vector is its Euclidean norm,
# var(Vec) = sum_i (Vec_i - Mn(Vec))^2 / |Vec|, dev(Vec) = sqrt(var(Vec)), and Lambda(M) is the
# vector of eigenvalues of M (so: with multiplicity). "distinct" variants are alternative
# readings that use each distinct eigenvalue once.
# --------------------------------------------------------------------------- #


def _exact(s: Surd, prec: int, detail: dict | None = None) -> Value:
    return Value(ball=s.ball(prec), key=("exact_value",) + s.key(), detail={"exact": repr(s), **(detail or {})})


def randic(c: Context, prec: int) -> Value:
    """Randić index R(G) = sum over edges uv of 1/sqrt(d(u) d(v)) (one term per unordered edge)."""
    deg = c.graph.degrees
    total = Surd()
    for u, v in c.graph.edges:
        total = total + Surd.sqrt(Fraction(1, deg[u] * deg[v]))
    return _exact(total, prec)


def _laplacian_variance_mult(g: Graph) -> Fraction:
    """var of the Laplacian eigenvalue vector, exactly: sum mu = 2m, sum mu^2 = tr(L^2) = M1 + 2m."""
    m1 = sum(d * d for d in g.degrees)
    return Fraction(m1 + 2 * g.m, g.n) - Fraction(2 * g.m, g.n) ** 2


def laplacian_deviation(c: Context, prec: int) -> Value:
    """dev(Lambda(L)), population form (1/n), eigenvalues with multiplicity. Closed form via traces."""
    var = _laplacian_variance_mult(c.graph)
    return _exact(Surd.sqrt(var), prec, {"variance": str(var), "formula": "((M1 + 2m)/n) - (2m/n)^2"})


def laplacian_deviation_sample(c: Context, prec: int) -> Value:
    """Alternative reading: sample standard deviation (1/(n-1)) of the Laplacian eigenvalues."""
    n = c.graph.n
    if n < 2:
        raise ValueError("needs n >= 2")
    var = _laplacian_variance_mult(c.graph) * Fraction(n, n - 1)
    return _exact(Surd.sqrt(var), prec, {"variance_sample": str(var)})


def _ball_stats(values: list[arb], prec: int) -> tuple[arb, arb]:
    """(mean, population variance) of a nonempty list of balls."""
    with ctx.workprec(prec):
        k = len(values)
        mean = sum(values, arb(0)) / k
        var = sum(((x - mean) ** 2 for x in values), arb(0)) / k
    return mean, var


def _sqrt_nonneg(x: arb, prec: int) -> arb:
    """sqrt of a ball known to enclose a nonnegative number (clip the negative part)."""
    with ctx.workprec(prec):
        lo, hi = spectral.arb_to_fraction_bounds(x)
        hi_b = arb(fmpq(hi.numerator, hi.denominator)) if hi > 0 else arb(0)
        if lo > 0:
            return x.sqrt()
        # enclosure of sqrt over [0, hi]
        top = hi_b.sqrt() if hi > 0 else arb(0)
        return arb(0).union(top)


def laplacian_deviation_distinct(c: Context, prec: int) -> Value:
    """Alternative reading: deviation (1/k) of the k DISTINCT Laplacian eigenvalues."""
    poly = c.poly("laplacian")
    roots = spectral.real_roots(poly, prec)
    _, var = _ball_stats([r.ball for r in roots], prec)
    return Value(ball=_sqrt_nonneg(var, prec), detail={"laplacian": _poly_detail(poly, roots)})


def _signed_roots(c: Context, prec: int) -> tuple[list[spectral.RealRoot], list[spectral.RealRoot], int]:
    """(negative roots, positive roots, multiplicity of 0) of the adjacency polynomial, certified.

    The factor x^k is split off exactly, so every remaining root is nonzero; its sign is
    certified once its isolating ball excludes 0 (else the precision is raised).
    """
    poly = c.poly("adjacency")
    coeffs = [int(x) for x in poly.coeffs()]
    k = 0
    while k < len(coeffs) and coeffs[k] == 0:
        k += 1
    q = fmpz_poly(coeffs[k:])
    roots = spectral.real_roots(q, prec) if q.degree() > 0 else []
    neg, pos = [], []
    for r in roots:
        if r.ball < 0:
            neg.append(r)
        elif r.ball > 0:
            pos.append(r)
        else:
            raise spectral.PrecisionError("sign of a nonzero eigenvalue not certified")
    return neg, pos, k


def _spectrum_symmetric(poly: fmpz_poly) -> bool:
    """charpoly(-x) = (-1)^n charpoly(x), i.e. the spectrum is symmetric about 0 (exact)."""
    coeffs = [int(x) for x in poly.coeffs()]
    n = len(coeffs) - 1
    return all(((-1) ** i) * a == ((-1) ** n) * a for i, a in enumerate(coeffs))


def adjacency_negative_norm(c: Context, prec: int) -> Value:
    """||Lambda^-||: Euclidean norm of the vector of negative adjacency eigenvalues (with multiplicity).

    If the spectrum is symmetric (e.g. bipartite graphs), sum_{lambda<0} lambda^2 = (1/2) tr(A^2) = m
    exactly, so the value is sqrt(m) and carries an exact key (needed to certify equality, e.g. stars).
    """
    poly = c.poly("adjacency")
    if _spectrum_symmetric(poly):
        return _exact(Surd.sqrt(c.graph.m), prec, {"symmetric_spectrum": True, "sum_neg_squares": c.graph.m})
    neg, pos, zero = _signed_roots(c, prec)
    with ctx.workprec(prec):
        s = sum((r.multiplicity * r.ball**2 for r in neg), arb(0))
        val = s.sqrt() if neg else arb(0)
    return Value(ball=val, detail={"symmetric_spectrum": False, "negative_roots": spectral.roots_json(neg)})


def adjacency_negative_norm_distinct(c: Context, prec: int) -> Value:
    """Alternative reading: norm of the vector of DISTINCT negative adjacency eigenvalues."""
    neg, _, _ = _signed_roots(c, prec)
    with ctx.workprec(prec):
        s = sum((r.ball**2 for r in neg), arb(0))
        val = s.sqrt() if neg else arb(0)
    return Value(ball=val, detail={"negative_roots": spectral.roots_json(neg)})


def adjacency_positive_variance(c: Context, prec: int) -> Value:
    """var(Lambda^+): population variance of the positive adjacency eigenvalues (with multiplicity)."""
    _, pos, _ = _signed_roots(c, prec)
    if not pos:
        raise ValueError("no positive eigenvalue (edgeless graph)")
    _, var = _ball_stats(spectral.expand(pos), prec)
    return Value(ball=var, detail={"positive_roots": spectral.roots_json(pos)})


def adjacency_positive_variance_distinct(c: Context, prec: int) -> Value:
    """Alternative reading: variance of the DISTINCT positive adjacency eigenvalues."""
    _, pos, _ = _signed_roots(c, prec)
    if not pos:
        raise ValueError("no positive eigenvalue (edgeless graph)")
    _, var = _ball_stats([r.ball for r in pos], prec)
    return Value(ball=var, detail={"positive_roots": spectral.roots_json(pos)})


def _wiener(g: Graph) -> int:
    total = 0
    for u, row in enumerate(g.distances):
        for v, d in enumerate(row):
            if v > u:
                if d is None:
                    raise ValueError("average distance needs a connected graph")
                total += d
    return total


def size_over_average_distance(c: Context, prec: int) -> Value:
    """m / l-bar, with l-bar = average distance over unordered pairs of distinct vertices = W / C(n,2)."""
    g = c.graph
    if g.n < 2:
        raise ValueError("needs n >= 2")
    w = _wiener(g)
    q = Fraction(g.m * g.n * (g.n - 1), 2 * w)
    with ctx.workprec(prec):
        ball = arb(fmpq(q.numerator, q.denominator))
    return Value(ball=ball, key=("exact_value", "rational", q.numerator, q.denominator),
                 detail={"m": g.m, "wiener": w, "value": str(q)})


REGISTRY: dict[str, Callable[[Context, int], Value]] = {
    "laplacian_energy": laplacian_energy,
    "laplacian_energy_path": laplacian_energy_path,
    "adjacency_second_smallest_mult": adjacency_second_smallest_mult,
    "adjacency_second_smallest_distinct": adjacency_second_smallest_distinct,
    "gravity_eigen_range": gravity_eigen_range,
    "randic": randic,
    "laplacian_deviation": laplacian_deviation,
    "laplacian_deviation_sample": laplacian_deviation_sample,
    "laplacian_deviation_distinct": laplacian_deviation_distinct,
    "adjacency_negative_norm": adjacency_negative_norm,
    "adjacency_negative_norm_distinct": adjacency_negative_norm_distinct,
    "adjacency_positive_variance": adjacency_positive_variance,
    "adjacency_positive_variance_distinct": adjacency_positive_variance_distinct,
    "size_over_average_distance": size_over_average_distance,
}
