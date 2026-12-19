"""Exact Laplacian energy and the Radenković–Gutman conjecture (main target)."""

from fractions import Fraction
from math import cos, pi

import networkx as nx
import pytest
from flint import arb, ctx, fmpq

from conjectures import RADENKOVIC_GUTMAN
from conjectures._schema import Add, Conjecture, Const, Inequality, Precondition, Reading, Var
from verify import invariants, report
from verify.core import Status, verify
from verify.graph import Graph, path_graph

# OEIS A000055: number of trees with n unlabelled vertices.
A000055 = {4: 2, 5: 3, 6: 6, 7: 11, 8: 23, 9: 47, 10: 106, 11: 235}


def _from_nx(g: nx.Graph) -> Graph:
    return Graph.from_edges(g.number_of_nodes(), g.edges())


def _contains(ball: arb, value: Fraction) -> bool:
    """Containment of an exact rational (converted at high precision, so its own radius is negligible)."""
    with ctx.workprec(1024):
        return ball.contains(arb(fmpq(value.numerator, value.denominator)))


@pytest.mark.parametrize("n", sorted(A000055))
def test_all_small_trees_hold(n):
    """Consistent with the literature (complete checks up to n = 18): no counterexample for n <= 11."""
    trees = list(nx.nonisomorphic_trees(n))
    assert len(trees) == A000055[n]
    for t in trees:
        res = verify(_from_nx(t), RADENKOVIC_GUTMAN)
        r = res.reading("standard")
        assert r.status is Status.HOLDS, t.edges()
        is_path = max(d for _, d in t.degree()) <= 2
        assert r.margin_exactly_zero == is_path


@pytest.mark.parametrize("n", [4, 7, 12, 20])
def test_star_laplacian_energy_is_exact_rational(n):
    """Spectrum of S_n is {0, 1^(n-2), n}, so LE(S_n) = n + (n-2)^2/n exactly."""
    star = _from_nx(nx.star_graph(n - 1))
    v = invariants.laplacian_energy(invariants.Context(star), 256)
    assert _contains(v.ball, Fraction(n) + Fraction((n - 2) ** 2, n))
    assert v.ball.rad() < arb(2) ** -200


@pytest.mark.parametrize("n", [4, 5, 9, 16, 25])
def test_path_energy_matches_closed_form(n):
    """Independent float check: Laplacian spectrum of P_n is 2 - 2 cos(pi k / n)."""
    closed = sum(abs(2 - 2 * cos(pi * k / n) - 2 * (n - 1) / n) for k in range(n))
    v = invariants.laplacian_energy(invariants.Context(path_graph(n)), 128)
    assert abs(float(v.ball.mid()) - closed) < 1e-12


def test_average_degree_as_exact_eigenvalue():
    """C4 has Laplacian spectrum {0, 2, 2, 4} and average degree 2: the exact-root branch must give LE = 4."""
    c4 = _from_nx(nx.cycle_graph(4))
    v = invariants.laplacian_energy(invariants.Context(c4), 64)
    assert v.detail["average_degree_is_eigenvalue"] is True
    assert _contains(v.ball, Fraction(4)) and v.ball.rad() == 0


def _variant(lhs, rhs, cid="test_variant") -> Conjecture:
    return Conjecture(
        id=cid,
        title="test-only variant",
        explanation="test-only",
        readings=(Reading("r", "test", Inequality(lhs=lhs, relation="<=", rhs=rhs)),),
        preconditions=(Precondition("tree"),),
        sources=(),
        status="target",
    )


def test_pipeline_reports_counterexample_for_reversed_inequality():
    """The reversed claim LE(T) <= LE(P_n) is false for the star: the pipeline must certify it."""
    rev = _variant(Var("laplacian_energy"), Var("laplacian_energy_path"))
    res = verify(_from_nx(nx.star_graph(7)), rev)
    assert res.reading("r").status is Status.COUNTEREXAMPLE
    assert res.reading("r").margin < 0


def test_undecidable_sign_is_never_a_counterexample(tmp_path):
    """margin = LE - (LE + 0) is exactly 0 but not provable by the key rule: must end UNDECIDED."""
    tricky = _variant(Add(Var("laplacian_energy"), Const(0)), Var("laplacian_energy"))
    res = verify(_from_nx(nx.star_graph(5)), tricky, precisions=(64, 128))
    r = res.reading("r")
    assert r.status is Status.UNDECIDED
    assert len(r.attempts) == 2
    assert not res.is_counterexample
    with pytest.raises(ValueError):
        report.write_counterexample(res, tmp_path)


def test_non_tree_and_too_small_rejected():
    assert verify(_from_nx(nx.cycle_graph(6)), RADENKOVIC_GUTMAN).readings[0].status is Status.PRECONDITION_FAILED
    assert verify(path_graph(3), RADENKOVIC_GUTMAN).readings[0].status is Status.PRECONDITION_FAILED
    forest = Graph.from_edges(5, [(0, 1), (2, 3)])
    assert verify(forest, RADENKOVIC_GUTMAN).readings[0].status is Status.PRECONDITION_FAILED
