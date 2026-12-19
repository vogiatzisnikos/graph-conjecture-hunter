"""Benchmark Graffiti 197: the known refutation must be found and certified, the traps must be caught."""

from math import cos, pi

import networkx as nx
import numpy as np
import pytest

from conjectures import GRAFFITI_197
from conjectures._schema import Conjecture, Inequality, Reading, Var
from search import invariants as fast
from verify import invariants, preconditions
from verify.core import Status, verify
from verify.graph import Graph


def cycle(n: int) -> Graph:
    return Graph.from_edges(n, [(i, (i + 1) % n) for i in range(n)])


def test_primary_reading_reproduces_the_published_refutation():
    """Primary reading = Roucairol & Cazenave's: multiplicity, E(v) without v."""
    assert GRAFFITI_197.primary.name == "mult_excl"
    res = verify(cycle(17), GRAFFITI_197)
    assert res.preconditions_ok
    assert res.reading("mult_excl").status is Status.COUNTEREXAMPLE


def test_c17_violates_only_the_multiplicity_readings():
    res = verify(cycle(17), GRAFFITI_197)
    assert res.counterexample_readings == ["mult_excl", "mult_incl"]
    assert res.reading("distinct_excl").status is Status.HOLDS
    assert res.reading("distinct_incl").status is Status.HOLDS


def test_c21_violates_all_readings():
    res = verify(cycle(21), GRAFFITI_197)
    assert res.counterexample_readings == [r.name for r in GRAFFITI_197.readings]


def test_c16_depends_on_the_even_vector_convention():
    """Trap 5: with v in E(v), even cycles satisfy sum D = sum E and C16 violates both eigenvalue readings."""
    res = verify(cycle(16), GRAFFITI_197)
    assert res.counterexample_readings == ["mult_incl", "distinct_incl"]
    assert res.reading("mult_excl").status is Status.PRECONDITION_FAILED
    assert preconditions.odd_even_distance_sums(cycle(16), include_self=True) == (128, 128)
    assert preconditions.odd_even_distance_sums(cycle(16), include_self=False) == (128, 112)


def test_paper_values_reproduced_for_c17():
    """Roucairol & Cazenave: lambda_{n-1} ~ -1.9659, gravity range ~ 1.7035."""
    c = invariants.Context(cycle(17))
    lam = invariants.adjacency_second_smallest_mult(c, 128).ball
    rng = invariants.gravity_eigen_range(c, 128).ball
    assert abs(float(lam.mid()) - 2 * cos(16 * pi / 17)) < 1e-15
    assert round(float(lam.mid()), 4) == -1.9659
    assert round(float(rng.mid()), 4) == 1.7035


@pytest.mark.parametrize("n", [9, 13, 17, 21, 25])
def test_gravity_range_matches_circulant_formula(n):
    """Independent check: Gr(C_n) is circulant, eigenvalues sum_j c_j cos(2 pi j k / n)."""
    cj = [0.0] + [4 / ((n - 1) * min(j, n - j)) for j in range(1, n)]
    mus = [sum(cj[j] * cos(2 * pi * j * k / n) for j in range(n)) for k in range(n)]
    v = invariants.gravity_eigen_range(invariants.Context(cycle(n)), 128)
    assert abs(float(v.ball.mid()) - (max(mus) - min(mus))) < 1e-12


@pytest.mark.parametrize("include_self", [True, False])
@pytest.mark.parametrize("n", range(5, 40, 2))
def test_odd_cycle_precondition_pattern(n, include_self):
    """Trap 2: for odd cycles sum D <= sum E holds iff n = 1 (mod 4) -- the paper's '1 + 4n' pattern --
    under both conventions for E(v)."""
    odd, even = preconditions.odd_even_distance_sums(cycle(n), include_self=include_self)
    assert (odd <= even) == (n % 4 == 1)


def test_c15_raw_margin_negative_but_precondition_fails():
    a = nx.to_numpy_array(nx.cycle_graph(15), dtype=np.int64)
    raw = fast.gravity_eigen_range(a) + fast.adjacency_second_smallest_mult(a)
    assert raw < 0  # would look like a counterexample ...
    res = verify(cycle(15), GRAFFITI_197)
    assert all(r.status is Status.PRECONDITION_FAILED for r in res.readings)  # ... but is not one
    assert preconditions.odd_even_distance_sums(cycle(15)) == (120, 105)
    assert preconditions.odd_even_distance_sums(cycle(17)) == (136, 153)
    assert preconditions.odd_even_distance_sums(cycle(17), include_self=False) == (136, 136)


def test_without_minus_sign_c17_is_no_counterexample():
    """Trap 1: the paper's printed form '2nd smallest eigenvalue <= range' is NOT violated by C17."""
    no_minus = Conjecture(
        id="g197_without_minus",
        title="test-only",
        explanation="test-only",
        readings=(
            Reading(
                "r",
                "paper's printed form",
                Inequality(Var("adjacency_second_smallest_mult"), "<=", Var("gravity_eigen_range")),
            ),
        ),
        preconditions=GRAFFITI_197.preconditions,
        sources=(),
        status="target",
    )
    assert verify(cycle(17), no_minus).reading("r").status is Status.HOLDS


@pytest.mark.parametrize(
    "reading,first,pattern",
    [
        ("mult_excl", 17, lambda n: n % 4 == 1),  # as published: cycles of length 1 + 4k >= 17
        ("distinct_excl", 21, lambda n: n % 4 == 1),
        ("mult_incl", 16, lambda n: n % 4 != 3),  # inclusive convention admits even cycles
        # C17 never violates a 'distinct' reading (margin +0.003), so odd cycles only from 21 on
        ("distinct_incl", 16, lambda n: n % 2 == 0 or (n % 4 == 1 and n >= 21)),
    ],
)
def test_smallest_cycle_counterexample_per_reading(reading, first, pattern):
    hits = [n for n in range(3, 41) if verify(cycle(n), GRAFFITI_197, readings=[reading]).is_counterexample]
    assert hits[0] == first
    assert hits == [n for n in range(first, 41) if pattern(n)]
