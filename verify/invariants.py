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


@dataclass
class Value:
    ball: arb
    # Exact identity of the quantity, if known: two values with equal keys are exactly equal.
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


REGISTRY: dict[str, Callable[[Context, int], Value]] = {
    "laplacian_energy": laplacian_energy,
    "laplacian_energy_path": laplacian_energy_path,
    "adjacency_second_smallest_mult": adjacency_second_smallest_mult,
    "adjacency_second_smallest_distinct": adjacency_second_smallest_distinct,
    "gravity_eigen_range": gravity_eigen_range,
}
