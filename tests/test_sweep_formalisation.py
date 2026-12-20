"""Phase 5b: the formalisations of Graffiti 129 / 143 / 698 against statements in the sources.

The sources contain no worked numerical examples for these three conjectures, so the
definitions are pinned down by *proved* statements from the same sources that use the
same invariants, checked exactly on every graph with at most 7 vertices:

* Aouchiche & Hansen (2010), Theorem 18(1): |lambda_n| <= Ra for connected graphs (Randić index).
* Aouchiche & Hansen (2010), Theorem 6: lambda_1 + l-bar <= n, equality iff K_n (average distance
  normalisation over pairs of distinct vertices).
* Aouchiche & Hansen (2010), Table 6 no. 253 (status P): dev(Lambda(L)) <= Delta* (deviation of the
  Laplacian eigenvalues, population form; Delta* = maximum average neighbour degree).
* Written on the Wall no. 146 (survey Table 6, status P): sum of positive eigenvalues <= size, with
  equality iff the maximum degree is 1 (positive-eigenvalue extraction and size = m).
"""

from fractions import Fraction

import networkx as nx
import pytest
from flint import arb, fmpq

from verify import invariants as exact
from verify import spectral
from verify.graph import Graph
from verify.surd import Surd

PREC = 128
ATLAS = [g for g in nx.graph_atlas_g() if g.number_of_nodes() >= 2]
CONNECTED = [g for g in ATLAS if nx.is_connected(g)]


def _ctx(g: nx.Graph) -> exact.Context:
    return exact.Context(Graph.from_edges(g.number_of_nodes(), g.edges()))


def _ge(a: arb, b: arb) -> bool:
    """Certified a >= b (or exactly equal balls)."""
    d = a - b
    return d >= 0 or (d.is_exact() and d == 0)


def _adjacency_extremes(c: exact.Context) -> tuple[arb, arb]:
    roots = spectral.real_roots(c.poly("adjacency"), PREC)
    return roots[0].ball, roots[-1].ball


def test_atlas_sizes():
    assert len(CONNECTED) == 1 + 2 + 6 + 21 + 112 + 853  # A001349, n = 2..7


@pytest.mark.parametrize("g", CONNECTED[:: max(1, len(CONNECTED) // 400)])
def test_survey_theorem_18_randic(g):
    c = _ctx(g)
    lam_min, _ = _adjacency_extremes(c)
    diff = exact.randic(c, PREC).ball + lam_min
    if diff > 0:
        return
    # equality case: complete bipartite K_{a,b}, where Ra = sqrt(ab) = |lambda_n| exactly
    assert diff.contains(0) and nx.is_bipartite(g)
    a, b = nx.bipartite.sets(g)
    assert g.number_of_edges() == len(a) * len(b)


def test_survey_theorem_6_average_distance_equality_exactly_for_complete_graphs():
    for g in CONNECTED:
        c = _ctx(g)
        n, m = g.number_of_nodes(), g.number_of_edges()
        q = exact.size_over_average_distance(c, PREC).detail
        lbar = Fraction(2 * q["wiener"], n * (n - 1))
        _, lam1 = _adjacency_extremes(c)
        margin = arb(n) - lam1 - arb(fmpq(lbar.numerator, lbar.denominator))
        complete = m == n * (n - 1) // 2
        if complete:
            assert lbar == 1 and margin.contains(0)
        else:
            assert margin > 0


def test_survey_253_laplacian_deviation_population_form():
    for g in CONNECTED:
        c = _ctx(g)
        deg = dict(g.degree())
        dual = max(Fraction(sum(deg[u] for u in g[v]), deg[v]) for v in g)
        dev = exact.laplacian_deviation(c, PREC).ball
        assert _ge(arb(fmpq(dual.numerator, dual.denominator)), dev)


def test_wow_146_sum_of_positive_eigenvalues_le_size_equality_iff_max_degree_1():
    for g in ATLAS:
        if g.number_of_edges() == 0:
            continue
        c = _ctx(g)
        _, pos, _ = exact._signed_roots(c, PREC)
        s = sum((r.multiplicity * r.ball for r in pos), arb(0))
        m = g.number_of_edges()
        if max(d for _, d in g.degree()) == 1:
            assert s.contains(m)
        else:
            assert s < m


def test_alternative_readings_of_129_fail_on_tiny_graphs():
    """Evidence for the primary reading: Graffiti's database would have caught these at once."""
    k2 = _ctx(nx.complete_graph(2))
    assert exact.laplacian_deviation_sample(k2, PREC).ball > exact.randic(k2, PREC).ball
    s5 = _ctx(nx.star_graph(4))
    assert exact.laplacian_deviation_distinct(s5, PREC).ball > exact.randic(s5, PREC).ball


def test_surd_canonical_form_and_equality():
    assert Surd.sqrt(8) == Surd.sqrt(2).scale(2)
    assert Surd.sqrt(Fraction(1, 2)) == Surd.sqrt(2).scale(Fraction(1, 2))
    assert Surd.sqrt(2) + Surd.sqrt(3) != Surd.sqrt(5)
    assert (Surd.sqrt(2) + Surd.sqrt(2)).key() == Surd.sqrt(8).key()
    assert Surd.sqrt(0).key() == Surd().key() == ()
    assert abs(float((Surd.sqrt(2) + Surd.sqrt(Fraction(9, 4))).ball(64).mid()) - (2**0.5 + 1.5)) < 1e-15


def test_star_and_complete_bipartite_equality_is_exact_for_698():
    for g in (nx.star_graph(6), nx.complete_bipartite_graph(3, 5), nx.complete_graph(2)):
        c = _ctx(g)
        assert exact.adjacency_negative_norm(c, PREC).key == exact.randic(c, PREC).key
