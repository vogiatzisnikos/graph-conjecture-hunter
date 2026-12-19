"""Phase 2: complete tree enumeration, float filter bound, and the pipeline."""

import subprocess
from itertools import combinations

import networkx as nx
import numpy as np
import pytest

from conjectures import RADENKOVIC_GUTMAN
from pipeline import complete_trees as pipe
from search import complete_trees as ct
from search import invariants as fast
from verify import invariants as exact
from verify.graph import Graph


def _all_parents(n: int) -> np.ndarray:
    out = subprocess.run([ct.gentreeg(), "-q", "-p", str(n)], capture_output=True, check=True).stdout
    return ct.parse_parent_arrays(out, n)


@pytest.mark.parametrize("n", [4, 7, 9, 11, 13])
def test_gentreeg_parse_gives_all_nonisomorphic_trees(n):
    parents = _all_parents(n)
    assert len(parents) == ct.A000055[n]
    graphs = [nx.Graph(ct.parents_to_edges(p)) for p in parents]
    assert all(nx.is_tree(g) and g.number_of_nodes() == n for g in graphs)
    if n <= 9:
        assert not any(nx.is_isomorphic(a, b) for a, b in combinations(graphs, 2))
    else:
        hashes = {nx.weisfeiler_lehman_graph_hash(g, iterations=n) for g in graphs}
        assert len(hashes) == len(graphs)


def test_batched_laplacian_and_energy_match_reference():
    parents = _all_parents(11)
    lap = ct.laplacians_from_parents(parents)
    le = ct.laplacian_energy_batch(lap)
    for p, value in zip(parents[:60], le[:60]):
        a = nx.to_numpy_array(nx.Graph(ct.parents_to_edges(p)), nodelist=range(11))
        assert abs(value - fast.laplacian_energy(a)) < 1e-12
    assert abs(ct.laplacian_energy_path(11) - fast.laplacian_energy_path(np.zeros((11, 11)))) < 1e-14


def test_is_path_flags_exactly_one_tree():
    parents = _all_parents(12)
    assert ct.is_path(parents).sum() == 1


@pytest.mark.parametrize("n", [5, 10, 20, 30, 45])
def test_float_error_within_bound_without_safety_factor(n):
    """Empirical sanity check of the a-priori bound (RIGOR.md) against exact Arb values."""
    bound = ct.le_error_bound(n)
    for seed in range(8):
        t = nx.random_labeled_tree(n, seed=seed)
        lap = ct.laplacians_from_parents(_parents_of(t))
        fl = float(ct.laplacian_energy_batch(lap)[0])
        ball = exact.laplacian_energy(exact.Context(Graph.from_edges(n, t.edges())), 256).ball
        assert abs(fl - float(ball.mid())) <= bound
    assert ct.epsilon(n) == pytest.approx(ct.SAFETY_FACTOR * (2 * ct.le_error_bound(n) + 4 * n * n * ct.U))


def _parents_of(t: nx.Graph) -> np.ndarray:
    n = t.number_of_nodes()
    parent = np.zeros((1, n), dtype=np.int64)
    for par, child in nx.bfs_edges(t, 0):
        parent[0, child] = par + 1
    return parent


def test_sharding_covers_everything_once():
    n = 13
    total = ct.run_shard(n, 0, 1, ct.epsilon(n))
    shards = [ct.run_shard(n, r, 5, ct.epsilon(n)) for r in range(5)]
    assert sum(s.count for s in shards) == total.count == ct.A000055[n]
    assert min(s.smallest[0][0] for s in shards) == pytest.approx(total.smallest[0][0])


def test_pipeline_record_and_claim(tmp_path):
    rec = pipe.run_n(10, workers=1, shards_per_worker=1, outdir=tmp_path / "cx")
    assert rec["count_matches_a000055"] and rec["claim_no_counterexample"]
    assert rec["candidates_below_epsilon"] == 1  # only the path itself
    path_entry = next(v for v in rec["verified"] if v["kind"] == "candidate")
    assert path_entry["exact_margin"] == "0 (exact)"
    assert rec["observed_error_over_epsilon"] < 1e-3
    pipe.write_records({10: rec}, tmp_path / "r.jsonl", tmp_path / "r.md")
    assert "| 10 | 106 | yes" in (tmp_path / "r.md").read_text()
    assert not (tmp_path / "cx").exists()


def test_pipeline_uses_the_main_target():
    assert RADENKOVIC_GUTMAN.id == "radenkovic_gutman_le_trees"
