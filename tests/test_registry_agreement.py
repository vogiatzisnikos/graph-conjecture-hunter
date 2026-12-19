"""Float registry (search/) and exact registry (verify/) must agree on random graphs."""

import networkx as nx
import numpy as np
import pytest

from search import invariants as fast
from verify import invariants as exact
from verify import preconditions
from verify.graph import Graph

TOL = 1e-8


def _random_connected(seed: int) -> nx.Graph:
    rng = np.random.default_rng(seed)
    while True:
        n = int(rng.integers(5, 13))
        g = nx.gnp_random_graph(n, float(rng.uniform(0.25, 0.7)), seed=int(rng.integers(1 << 30)))
        if nx.is_connected(g):
            return g


GRAPHS = [("gnp", s, _random_connected(s)) for s in range(25)] + [
    ("tree", s, nx.random_labeled_tree(int(5 + s % 15), seed=s)) for s in range(25)
]


@pytest.mark.parametrize("kind,seed,g", GRAPHS, ids=[f"{k}-{s}" for k, s, _ in GRAPHS])
def test_registries_agree(kind, seed, g):
    a = nx.to_numpy_array(g, nodelist=range(g.number_of_nodes()), dtype=np.int64)
    G = Graph.from_edges(g.number_of_nodes(), g.edges())
    ctx = exact.Context(G)
    for name, f in fast.REGISTRY.items():
        approx = f(a)
        ball = exact.REGISTRY[name](ctx, 128).ball
        assert abs(approx - float(ball.mid())) < TOL + float(ball.rad()), name
    for incl in (True, False):
        assert fast.odd_even_distance_sums(a, incl) == preconditions.odd_even_distance_sums(G, incl)


def test_registries_have_same_names():
    assert set(fast.REGISTRY) == set(exact.REGISTRY)
