"""Batched graph search (search/complete_graphs.py): parser, completeness of sharding, error bounds."""

import subprocess

import networkx as nx
import numpy as np
import pytest

import conjectures
from search import complete_graphs as cg
from verify import invariants as exact
from verify.graph import Graph

SWEEP = [c for c in conjectures.REGISTRY.values() if c.status == "sweep-candidate"]


@pytest.mark.parametrize("n", [1, 2, 3, 5, 7, 8])
def test_batch_parser_and_encoder_match_networkx(n):
    out = subprocess.run([cg.geng(), "-q", str(n)], capture_output=True, check=True).stdout
    lines = out.split()
    a = cg.parse_graph6_batch(out, n)
    assert len(a) == cg.A000088[n]
    for mat, line in zip(a, lines):
        ref = nx.to_numpy_array(nx.from_graph6_bytes(line), nodelist=range(n), dtype=np.uint8)
        assert (mat == ref).all()
        assert cg._encode_g6(mat) == line.decode()


@pytest.mark.parametrize("conj", SWEEP, ids=[c.id for c in SWEEP])
def test_shards_partition_the_class(conj):
    n, mod = 7, 5
    connected = any(p.name == "connected" for p in conj.preconditions)
    whole = cg.run_shard(conj, n, connected, 0, 1)
    parts = [cg.run_shard(conj, n, connected, r, mod) for r in range(mod)]
    assert sum(p.count for p in parts) == whole.count == (cg.A001349 if connected else cg.A000088)[n]
    for reading in conj.readings:
        a = sorted(c for p in parts for c in p.readings[reading.name].candidates)
        assert a == sorted(whole.readings[reading.name].candidates)


def _random_graphs():
    rng = np.random.default_rng(20261220)
    out = []
    for _ in range(120):
        n = int(rng.integers(2, 13))
        g = nx.gnp_random_graph(n, float(rng.uniform(0.1, 0.9)), seed=int(rng.integers(1 << 30)))
        out.append(g)
    # structured graphs with many zero / repeated eigenvalues
    out += [nx.complete_bipartite_graph(3, 7), nx.star_graph(10), nx.petersen_graph(), nx.empty_graph(6),
            nx.disjoint_union(nx.complete_graph(4), nx.cycle_graph(5)), nx.path_graph(11), nx.hypercube_graph(3)]
    return [nx.convert_node_labels_to_integers(g) for g in out]


GRAPHS = _random_graphs()
RIGOROUS = [name for name, inv in cg.INVARIANTS.items() if inv.err is not None]


def test_error_bounds_hold_without_safety_factor():
    """Every float value is within the a priori bound (no factor 1000) of the exact Arb value."""
    worst = {name: 0.0 for name in RIGOROUS}
    for g in GRAPHS:
        n = g.number_of_nodes()
        a = nx.to_numpy_array(g, nodelist=range(n), dtype=np.uint8)[None]
        b = cg.Batch(a)
        ctx = exact.Context(Graph.from_edges(n, g.edges()))
        for name in RIGOROUS:
            if name == "size_over_average_distance" and not nx.is_connected(g):
                continue
            if name == "adjacency_positive_variance" and g.number_of_edges() == 0:
                continue
            approx = float(cg.INVARIANTS[name].fn(b)[0])
            ball = exact.REGISTRY[name](ctx, 256).ball
            err = abs(approx - float(ball.mid())) + float(ball.rad())
            bound = cg.INVARIANTS[name].err(n)
            assert err <= bound, (name, nx.to_graph6_bytes(g), err, bound)
            worst[name] = max(worst[name], err / bound)
    assert all(v < 1 for v in worst.values())


def test_alternative_float_values_agree_with_exact_values():
    for g in GRAPHS:
        n = g.number_of_nodes()
        if g.number_of_edges() == 0:
            continue
        a = nx.to_numpy_array(g, nodelist=range(n), dtype=np.uint8)[None]
        b = cg.Batch(a)
        ctx = exact.Context(Graph.from_edges(n, g.edges()))
        for name, inv in cg.INVARIANTS.items():
            if inv.err is not None:
                continue
            approx = float(inv.fn(b)[0])
            assert abs(approx - float(exact.REGISTRY[name](ctx, 256).ball.mid())) < 1e-7, name


@pytest.mark.parametrize("n", range(2, 13))
def test_zero_threshold_is_valid_up_to_12(n):
    tau = cg.zero_threshold(n)
    assert cg.delta_adj(n) < tau / 2


def test_zero_threshold_separates_on_singular_graphs():
    for g in GRAPHS:
        n = g.number_of_nodes()
        a = nx.to_numpy_array(g, nodelist=range(n), dtype=np.float64)
        lam = np.linalg.eigvalsh(a)
        tau = cg.zero_threshold(n)
        # exact nullity from the characteristic polynomial (x^k factor)
        coeffs = exact.Context(Graph.from_edges(n, g.edges())).poly("adjacency").coeffs()
        k = next(i for i, c in enumerate(coeffs) if c != 0)
        assert int((np.abs(lam) <= tau).sum()) == k


@pytest.mark.parametrize("conj", SWEEP, ids=[c.id for c in SWEEP])
def test_primary_reading_has_rigorous_epsilon(conj):
    primary = conj.readings[0]
    for n in range(2, 13):
        eps = cg.epsilon(primary.inequality.margin(), n)
        assert eps is not None and 0 < eps < 1e-6
