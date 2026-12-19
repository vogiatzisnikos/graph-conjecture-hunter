"""Complete enumeration of all n-vertex trees (nauty gentreeg) with batched float64 Laplacian energy.

Only a *filter*: every tree whose float margin is below the rigorous threshold
``epsilon(n)`` (see RIGOR.md) must be re-checked exactly by ``verify/``; that is
done by ``pipeline/``, not here (search/ never imports verify/).

margin(T) = LE(T) - LE(P_n); a counterexample to Radenković–Gutman has margin < 0.
"""

from __future__ import annotations

import heapq
import shutil
import subprocess
import time
from dataclasses import dataclass, field

import numpy as np

U = 2.0**-53  # unit roundoff of IEEE double
SAFETY_FACTOR = 1000.0
CHUNK_BYTES = 1 << 20

# OEIS A000055: number of (unlabelled) trees with n vertices.
A000055 = {
    1: 1, 2: 1, 3: 1, 4: 2, 5: 3, 6: 6, 7: 11, 8: 23, 9: 47, 10: 106, 11: 235, 12: 551, 13: 1301,
    14: 3159, 15: 7741, 16: 19320, 17: 48629, 18: 123867, 19: 317955, 20: 823065, 21: 2144505,
    22: 5623756, 23: 14828074, 24: 39299897, 25: 104636890, 26: 279793450, 27: 751065460,
    28: 2023443032, 29: 5469566585, 30: 14830871802,
}  # fmt: skip


# --------------------------------------------------------------------------- #
# Rigorous float error bound (derivation in RIGOR.md)
# --------------------------------------------------------------------------- #


def eig_backward_constant(n: int) -> float:
    """p(n) in |mu_hat - mu| <= p(n) u ||L||_2 (LAPACK symmetric eigensolver); deliberately pessimistic."""
    return float(n * n)


def le_error_bound(n: int) -> float:
    """Upper bound on |LE_float - LE| for an n-vertex tree (before the safety factor)."""
    norm_l = 2.0 * (n - 1)  # ||L||_2 <= 2 * max degree <= 2(n-1)
    delta_eig = eig_backward_constant(n) * U * norm_l  # per eigenvalue (Weyl)
    delta_dbar = 2.0 * U  # rounding of 2(n-1)/n
    per_term_rounding = 2.0 * n * U  # |mu - dbar| <= 2n, subtraction/abs relative error <= u
    summation = 2.0 * n**3 * U  # n terms, each <= 2n: recursive summation error <= n u sum
    return n * (delta_eig + delta_dbar + per_term_rounding) + summation


def epsilon(n: int) -> float:
    """Filter threshold: any tree with float margin < epsilon(n) is verified exactly.

    margin = LE(T) - LE(P_n): both LE values carry the error bound, plus the final subtraction
    (|margin| <= 4n^2, relative error u).
    """
    return SAFETY_FACTOR * (2.0 * le_error_bound(n) + 4.0 * n * n * U)


# --------------------------------------------------------------------------- #
# nauty
# --------------------------------------------------------------------------- #


def find_binary(*names: str) -> str:
    for name in names:
        path = shutil.which(name)
        if path:
            return path
    raise FileNotFoundError(f"none of {names} found on PATH (install nauty)")


def gentreeg() -> str:
    return find_binary("gentreeg", "nauty-gentreeg")


# --------------------------------------------------------------------------- #
# Vectorised parsing and Laplacian energy
# --------------------------------------------------------------------------- #


def parse_parent_arrays(buf: bytes, n: int) -> np.ndarray:
    """Parse gentreeg -p output (lines of n integers, 1-based parents, root has parent 0).

    Requires n <= 99 (numbers have at most two digits). Returns (B, n) int array.
    """
    if n > 99:
        raise ValueError("parser supports n <= 99")
    a = np.frombuffer(buf, dtype=np.uint8)
    dig = (a >= 48) & (a <= 57)
    prev = np.concatenate(([False], dig[:-1]))
    nxt = np.concatenate((dig[1:], [False]))
    starts = np.flatnonzero(dig & ~prev)
    d = a.astype(np.int64) - 48
    two = nxt[starts]
    vals = np.where(two, d[starts] * 10 + d[np.minimum(starts + 1, len(d) - 1)], d[starts])
    if vals.size % n:
        raise ValueError("token count is not a multiple of n")
    return vals.reshape(-1, n)


def laplacians_from_parents(parents: np.ndarray) -> np.ndarray:
    """(B, n) parent arrays -> (B, n, n) float64 Laplacians (integer-valued, exact in float)."""
    b, n = parents.shape
    onehot = (parents[:, :, None] - 1) == np.arange(n)[None, None, :]  # child i -> parent j
    adj = onehot | onehot.transpose(0, 2, 1)
    lap = -adj.astype(np.float64)
    idx = np.arange(n)
    lap[:, idx, idx] = adj.sum(axis=2)
    return lap


def laplacian_energy_batch(lap: np.ndarray) -> np.ndarray:
    n = lap.shape[1]
    mu = np.linalg.eigvalsh(lap)
    return np.abs(mu - 2.0 * (n - 1) / n).sum(axis=1)


def laplacian_energy_path(n: int) -> float:
    mu = 2.0 - 2.0 * np.cos(np.pi * np.arange(n) / n)
    return float(np.abs(mu - 2.0 * (n - 1) / n).sum())


def is_path(parents: np.ndarray) -> np.ndarray:
    b, n = parents.shape
    deg = np.zeros((b, n), dtype=np.int64)
    rows = np.repeat(np.arange(b), n - 1)
    child = np.tile(np.arange(1, n), b)
    par = parents[:, 1:].reshape(-1) - 1
    np.add.at(deg, (rows, child), 1)
    np.add.at(deg, (rows, par), 1)
    return deg.max(axis=1) <= 2


def parents_to_edges(parent: np.ndarray) -> list[tuple[int, int]]:
    return [(i, int(p) - 1) for i, p in enumerate(parent) if p > 0]


# --------------------------------------------------------------------------- #
# Worker
# --------------------------------------------------------------------------- #


@dataclass
class ShardResult:
    n: int
    res: int
    mod: int
    count: int = 0
    candidates: list[tuple[float, list[int]]] = field(default_factory=list)  # margin < eps (or non-finite)
    smallest: list[tuple[float, list[int]]] = field(default_factory=list)  # k smallest non-path margins
    seconds: float = 0.0


def run_shard(n: int, res: int, mod: int, eps: float, keep: int = 5, batch: int = 8192) -> ShardResult:
    """Enumerate one gentreeg shard and filter it."""
    t0 = time.perf_counter()
    out = ShardResult(n, res, mod)
    le_path = laplacian_energy_path(n)
    heap: list[tuple[float, list[int]]] = []  # max-heap via negated margins
    cmd = [gentreeg(), "-q", "-p", str(n), f"{res}/{mod}"]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        assert proc.stdout is not None
        rest = b""
        pending: list[np.ndarray] = []
        pending_rows = 0

        def flush(arrays: list[np.ndarray]) -> None:
            nonlocal heap
            parents = np.concatenate(arrays)
            for s in range(0, len(parents), batch):
                p = parents[s : s + batch]
                margin = laplacian_energy_batch(laplacians_from_parents(p)) - le_path
                out.count += len(p)
                bad = ~np.isfinite(margin) | (margin < eps)
                for i in np.flatnonzero(bad):
                    out.candidates.append((float(margin[i]), p[i].tolist()))
                nonpath = ~is_path(p)
                cand = np.flatnonzero(nonpath)
                if cand.size:
                    top = cand[np.argsort(margin[cand])[:keep]]
                    for i in top:
                        item = (-float(margin[i]), p[i].tolist())
                        if len(heap) < keep:
                            heapq.heappush(heap, item)
                        elif item[0] > heap[0][0]:
                            heapq.heapreplace(heap, item)

        while True:
            chunk = proc.stdout.read(CHUNK_BYTES)
            if not chunk:
                break
            data = rest + chunk
            cut = data.rfind(b"\n") + 1
            rest = data[cut:]
            if cut:
                arr = parse_parent_arrays(data[:cut], n)
                pending.append(arr)
                pending_rows += len(arr)
                if pending_rows >= batch:
                    flush(pending)
                    pending, pending_rows = [], 0
        if rest.strip():
            pending.append(parse_parent_arrays(rest, n))
        if pending:
            flush(pending)
    if proc.returncode:
        raise RuntimeError(f"{cmd} exited with {proc.returncode}")
    out.smallest = sorted((-m, p) for m, p in heap)
    out.seconds = time.perf_counter() - t0
    return out
