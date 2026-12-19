"""The verifier's own graph6 codec, checked against networkx (tests only, never at runtime)."""

import random

import networkx as nx
import pytest

from verify import graph6
from verify.graph6 import Graph6Error


def _random_graph(n: int, p: float, seed: int) -> nx.Graph:
    return nx.gnp_random_graph(n, p, seed=seed)


CASES = [(n, p, s) for n in (0, 1, 2, 3, 5, 8, 13, 31, 62, 63, 64, 100) for p in (0.0, 0.3, 1.0) for s in (0, 1)]


@pytest.mark.parametrize("n,p,seed", CASES)
def test_decode_matches_networkx(n, p, seed):
    g = _random_graph(n, p, seed)
    s = nx.to_graph6_bytes(g, header=False).decode().strip()
    dn, edges = graph6.decode(s)
    assert dn == n
    assert sorted(edges) == sorted((min(u, v), max(u, v)) for u, v in g.edges())


@pytest.mark.parametrize("n,p,seed", CASES)
def test_encode_matches_networkx(n, p, seed):
    g = _random_graph(n, p, seed)
    expected = nx.to_graph6_bytes(g, header=False).decode().strip()
    assert graph6.encode(n, list(g.edges())) == expected


def test_large_n_roundtrip_against_networkx():
    g = nx.gnm_random_graph(300, 900, seed=7)
    s = graph6.encode(300, list(g.edges()))
    assert s.startswith("~")
    back = nx.from_graph6_bytes(s.encode())
    assert sorted(map(sorted, back.edges())) == sorted(map(sorted, g.edges()))
    n, edges = graph6.decode(s)
    assert n == 300 and sorted(edges) == sorted((min(u, v), max(u, v)) for u, v in g.edges())


def test_header_is_accepted():
    n, edges = graph6.decode(">>graph6<<Dhc\n")
    assert n == 5 and len(edges) == 5


@pytest.mark.parametrize(
    "bad",
    [
        "",  # empty
        "D h",  # invalid character
        "Dh",  # too short for n = 5
        "Dhcc",  # too long
        "Bh",  # n = 3 has 3 bits: padding bits set
        ":Fa@x^",  # sparse6
        "&Bo",  # digraph6
        "~??~",  # non-canonical 4-byte count for n <= 62
    ],
)
def test_invalid_input_rejected(bad):
    with pytest.raises(Graph6Error):
        graph6.decode(bad)


def test_random_edge_orders_encode_identically():
    rng = random.Random(3)
    g = nx.gnp_random_graph(20, 0.4, seed=3)
    edges = [(v, u) if rng.random() < 0.5 else (u, v) for u, v in g.edges()]
    rng.shuffle(edges)
    assert graph6.encode(20, edges) == nx.to_graph6_bytes(g, header=False).decode().strip()
