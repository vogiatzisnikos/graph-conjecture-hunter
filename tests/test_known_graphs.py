"""Every graph documented in a conjecture file must get exactly its documented status."""

import pytest

import conjectures
from verify.core import verify
from verify.graph import Graph

CASES = [(c, kg) for c in conjectures.REGISTRY.values() for kg in c.known_graphs]


@pytest.mark.parametrize("conj,kg", CASES, ids=[f"{c.id}:{kg.label}" for c, kg in CASES])
def test_known_graph_status(conj, kg):
    result = verify(Graph.from_graph6(kg.graph6), conj)
    assert {r.reading: r.status.value for r in result.readings} == kg.expected


def test_conjecture_roles():
    statuses = [c.status for c in conjectures.REGISTRY.values()]
    assert statuses.count("target") == 1 and statuses.count("benchmark-refuted") == 1
    assert set(statuses) <= {"target", "benchmark-refuted", "sweep-candidate"}


def test_benchmark_has_a_documented_counterexample():
    bench = [c for c in conjectures.REGISTRY.values() if c.status == "benchmark-refuted"]
    assert any("COUNTEREXAMPLE" in kg.expected.values() for c in bench for kg in c.known_graphs)
