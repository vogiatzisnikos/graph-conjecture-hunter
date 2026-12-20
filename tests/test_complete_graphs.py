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


@pytest.mark.parametrize("n,mod", [(6, 1), (7, 3)])
def test_combined_run_equals_separate_runs(n, mod):
    """One geng stream for all sweep candidates gives exactly the per-conjecture results."""
    combined = [cg.run_shard_multi(SWEEP, n, r, mod) for r in range(mod)]
    assert all(not s.geng_connected for s in combined)  # 129/698 need all graphs
    assert sum(s.count for s in combined) == cg.A000088[n]
    assert sum(s.count_connected for s in combined) == cg.A001349[n]
    for conj in SWEEP:
        connected = cg.requires_connected(conj)
        separate = [cg.run_shard(conj, n, connected, r, mod) for r in range(mod)]
        assert sum(s.class_count(conj) for s in combined) == sum(s.count for s in separate)
        for reading in conj.readings:
            name = reading.name
            for field_ in ("candidates", "smallest"):
                got = sorted(c for s in combined for c in getattr(s.conj[conj.id][name], field_))
                want = sorted(c for s in separate for c in getattr(s.readings[name], field_))
                assert got == want, (conj.id, name, field_)
            assert sum(s.conj[conj.id][name].n_nan for s in combined) == sum(
                s.readings[name].n_nan for s in separate
            )


def test_combined_run_with_only_connected_classes_uses_geng_c():
    conj = conjectures.get("graffiti_143")
    s = cg.run_shard_multi([conj], 6, 0, 1)
    assert s.geng_connected and s.count == cg.A001349[6] and s.count_connected is None


def test_run_shard_rejects_wrong_class():
    with pytest.raises(ValueError):
        cg.run_shard(conjectures.get("graffiti_129"), 6, True, 0, 1)


def test_batched_distinct_readings_match_per_graph_registry():
    """The vectorised distinct-eigenvalue readings agree with search/invariants.py on all graphs, n = 7."""
    from search import invariants as single

    n = 7
    out = subprocess.run([cg.geng(), "-q", str(n)], capture_output=True, check=True).stdout
    b = cg.Batch(cg.parse_graph6_batch(out, n))
    for name in ("laplacian_deviation_distinct", "adjacency_negative_norm_distinct",
                 "adjacency_positive_variance_distinct"):
        got = cg.INVARIANTS[name].fn(b)
        for a, g in zip(b.a, got):
            try:
                want = single.REGISTRY[name](a.astype(np.int64))
            except IndexError:  # no positive eigenvalue (edgeless graph): undefined, NaN in the batch
                want = float("nan")
            if np.isnan(want) or np.isnan(g):
                assert np.isnan(want) and np.isnan(g), name
            else:
                assert abs(g - want) < 1e-12, name


def test_combined_record_labels_class_selection(tmp_path):
    from pipeline import complete_graphs as pcg

    recs = pcg.run_n_multi(["graffiti_129", "graffiti_143"], 6, 1, 1, tmp_path)
    assert recs["graffiti_129"]["combined_run"]["class_selection"] == "all generated graphs"
    assert recs["graffiti_143"]["combined_run"]["class_selection"] == "exact BFS connectivity test"
    assert recs["graffiti_143"]["graphs_generated"] == cg.A001349[6]
    assert all(r["count_matches_oeis"] for r in recs.values())
