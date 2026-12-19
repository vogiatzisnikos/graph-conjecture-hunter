"""Fast float64 invariant registry (numpy) for the search.

Independent of ``verify/`` by design (project rule 4): nothing here is imported
from the verifier, and the verifier imports nothing from here. Results are
approximations; only ``verify/`` may confirm a counterexample.

All functions take a dense symmetric 0/1 adjacency matrix ``A`` (numpy array).
"""

from __future__ import annotations

from typing import Callable

import numpy as np

DISTINCT_TOL = 1e-9


def laplacian(a: np.ndarray) -> np.ndarray:
    return np.diag(a.sum(axis=1)) - a


def laplacian_energy(a: np.ndarray) -> float:
    n = a.shape[0]
    m = a.sum() / 2.0
    mu = np.linalg.eigvalsh(laplacian(a).astype(float))
    return float(np.abs(mu - 2.0 * m / n).sum())


def laplacian_energy_path(a: np.ndarray) -> float:
    """LE(P_n) from the closed-form Laplacian spectrum of the path, 2 - 2cos(pi k / n), k = 0..n-1."""
    n = a.shape[0]
    mu = 2.0 - 2.0 * np.cos(np.pi * np.arange(n) / n)
    return float(np.abs(mu - 2.0 * (n - 1) / n).sum())


def adjacency_second_smallest_mult(a: np.ndarray) -> float:
    return float(np.linalg.eigvalsh(a.astype(float))[1])


def adjacency_second_smallest_distinct(a: np.ndarray) -> float:
    lam = np.linalg.eigvalsh(a.astype(float))
    for x in lam[1:]:
        if x - lam[0] > DISTINCT_TOL:
            return float(x)
    raise ValueError("fewer than two distinct eigenvalues")


def distance_matrix(a: np.ndarray) -> np.ndarray:
    """All-pairs distances by frontier expansion with boolean matrix products; inf if unreachable."""
    n = a.shape[0]
    adj = a.astype(bool)
    dist = np.full((n, n), np.inf)
    np.fill_diagonal(dist, 0.0)
    reached = np.eye(n, dtype=bool)
    frontier = reached.copy()
    k = 0
    while frontier.any():
        k += 1
        nxt = (frontier.astype(np.int64) @ adj.astype(np.int64)).astype(bool) & ~reached
        dist[nxt] = k
        reached |= nxt
        frontier = nxt
    return dist


def gravity_matrix(a: np.ndarray) -> np.ndarray:
    n = a.shape[0]
    deg = a.sum(axis=1).astype(float)
    d = distance_matrix(a)
    with np.errstate(divide="ignore"):
        inv = np.where(np.isfinite(d) & (d > 0), 1.0 / d, 0.0)
    return np.outer(deg, deg) * inv / (n - 1)


def gravity_eigen_range(a: np.ndarray) -> float:
    mu = np.linalg.eigvalsh(gravity_matrix(a))
    return float(mu[-1] - mu[0])


def odd_even_distance_sums(a: np.ndarray, include_self: bool = True) -> tuple[int, int]:
    d = distance_matrix(a)
    fin = d[np.isfinite(d)].astype(np.int64)
    odd = int((fin % 2 == 1).sum())
    even = int(fin.size - odd) - (0 if include_self else a.shape[0])
    return odd, even


REGISTRY: dict[str, Callable[[np.ndarray], float]] = {
    "laplacian_energy": laplacian_energy,
    "laplacian_energy_path": laplacian_energy_path,
    "adjacency_second_smallest_mult": adjacency_second_smallest_mult,
    "adjacency_second_smallest_distinct": adjacency_second_smallest_distinct,
    "gravity_eigen_range": gravity_eigen_range,
}
