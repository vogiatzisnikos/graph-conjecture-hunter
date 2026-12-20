"""Complete enumeration of graphs (nauty geng) with batched float64 margins for a conjecture.

Only a *filter*: every graph whose float margin in a rigorous reading is below
``epsilon(reading, n)`` must be re-checked exactly by ``verify/`` (done by
``pipeline/``; search/ never imports verify/). Readings whose invariants have no
proven float error bound (the "distinct eigenvalue" alternatives, which need a
float tolerance to group equal eigenvalues) are evaluated too, but no bound is
ever claimed for them; their candidates are only used to look for reading findings.

Error model (derivation in RIGOR.md, section 2): LAPACK's symmetric eigensolver is
backward stable, so each computed eigenvalue of an integer matrix M is within
delta(M) = p(n) u ||M||_2 of the true one, with p(n) = n^2 (deliberately pessimistic).
"""

from __future__ import annotations

import heapq
import shutil
import subprocess
import time
from dataclasses import dataclass, field
from typing import Callable

import numpy as np

from conjectures._schema import Add, Const, Conjecture, Expr, Mul, Neg, Sub, Var

U = 2.0**-53
SAFETY_FACTOR = 1000.0
NONRIGOROUS_THRESHOLD = 1e-6  # alternative readings: candidates for exact checking, no claim
CHUNK_BYTES = 1 << 20

# OEIS A000088 (all graphs) and A001349 (connected graphs), n = 1..12.
A000088 = {1: 1, 2: 2, 3: 4, 4: 11, 5: 34, 6: 156, 7: 1044, 8: 12346, 9: 274668, 10: 12005168,
           11: 1018997864, 12: 165091172592}  # fmt: skip
A001349 = {1: 1, 2: 1, 3: 2, 4: 6, 5: 21, 6: 112, 7: 853, 8: 11117, 9: 261080, 10: 11716571,
           11: 1006700565, 12: 164059830476}  # fmt: skip


def geng() -> str:
    for name in ("geng", "nauty-geng"):
        path = shutil.which(name)
        if path:
            return path
    raise FileNotFoundError("geng not found on PATH (install nauty)")


# --------------------------------------------------------------------------- #
# Vectorised graph6 decoding (independent of verify/graph6.py, project rule 4)
# --------------------------------------------------------------------------- #


def _g6_index(n: int) -> tuple[np.ndarray, np.ndarray]:
    """Row/column of each bit in graph6 order: column j = 1..n-1, row i = 0..j-1."""
    rows, cols = [], []
    for j in range(1, n):
        for i in range(j):
            rows.append(i)
            cols.append(j)
    return np.array(rows, dtype=np.int64), np.array(cols, dtype=np.int64)


def parse_graph6_batch(buf: bytes, n: int) -> np.ndarray:
    """Lines of graph6 for a fixed n <= 62 -> (B, n, n) uint8 adjacency matrices."""
    if not 1 <= n <= 62:
        raise ValueError("batch parser supports 1 <= n <= 62")
    nbits = n * (n - 1) // 2
    nchars = (nbits + 5) // 6
    width = 1 + nchars + 1  # size byte, data, newline
    raw = np.frombuffer(buf, dtype=np.uint8)
    if raw.size % width:
        raise ValueError("buffer is not a whole number of fixed-width graph6 lines")
    lines = raw.reshape(-1, width)
    if not (lines[:, 0] == 63 + n).all() or not (lines[:, -1] == 10).all():
        raise ValueError("unexpected graph6 header or line terminator")
    data = lines[:, 1:-1].astype(np.uint8) - 63
    bits = np.unpackbits(data[:, :, None], axis=2)[:, :, 2:].reshape(len(lines), -1)[:, :nbits]
    a = np.zeros((len(lines), n, n), dtype=np.uint8)
    r, c = _g6_index(n)
    a[:, r, c] = bits
    a[:, c, r] = bits
    return a


# --------------------------------------------------------------------------- #
# Batched invariants with a priori absolute error bounds
# --------------------------------------------------------------------------- #


class Batch:
    """Lazily computed float data of a batch of adjacency matrices (B, n, n)."""

    def __init__(self, a: np.ndarray):
        self.a = a
        self.n = a.shape[1]
        self._cache: dict[str, np.ndarray] = {}

    def get(self, key: str, fn: Callable[[], np.ndarray]) -> np.ndarray:
        if key not in self._cache:
            self._cache[key] = fn()
        return self._cache[key]

    @property
    def af(self) -> np.ndarray:
        return self.get("af", lambda: self.a.astype(np.float64))

    @property
    def deg(self) -> np.ndarray:
        return self.get("deg", lambda: self.a.sum(axis=2, dtype=np.int64))

    @property
    def m(self) -> np.ndarray:
        return self.get("m", lambda: self.deg.sum(axis=1) // 2)

    @property
    def adj_eigs(self) -> np.ndarray:
        return self.get("adj_eigs", lambda: np.linalg.eigvalsh(self.af))

    @property
    def lap_eigs(self) -> np.ndarray:
        def f():
            lap = -self.af
            idx = np.arange(self.n)
            lap[:, idx, idx] = self.deg
            return np.linalg.eigvalsh(lap)

        return self.get("lap_eigs", f)

    @property
    def wiener(self) -> np.ndarray:
        """Sum of distances over unordered pairs (exact integers); -1 if disconnected."""

        def f():
            b, n = self.a.shape[:2]
            adj = self.a.astype(np.int32)
            reached = np.broadcast_to(np.eye(n, dtype=bool), (b, n, n)).copy()
            frontier = reached.copy()
            total = np.zeros(b, dtype=np.int64)
            k = 0
            while frontier.any():
                k += 1
                nxt = (np.matmul(frontier.astype(np.int32), adj) > 0) & ~reached
                total += k * nxt.sum(axis=(1, 2))
                reached |= nxt
                frontier = nxt
            total //= 2
            total[~reached.all(axis=(1, 2))] = -1
            return total

        return self.get("wiener", f)


def delta_adj(n: int) -> float:
    """Eigenvalue error bound for A: ||A||_2 <= n - 1."""
    return n * n * U * max(n - 1, 1)


def zero_threshold(n: int) -> float:
    """Exact zero/nonzero classification of adjacency eigenvalues.

    The nonzero eigenvalues of an integer matrix have product +-c with c a nonzero integer
    coefficient of the characteristic polynomial, and each has |lambda| <= n - 1; hence every
    nonzero eigenvalue satisfies |lambda| >= (n-1)^-(n-1). With tau half of that and
    delta_adj(n) < tau / 2, the sign classification |lambda_hat| > tau is exact.
    """
    tau = 0.5 * float(max(n - 1, 1)) ** -(n - 1)
    if not delta_adj(n) < tau / 2:
        raise ValueError(f"n = {n}: float eigenvalues cannot separate zero from nonzero eigenvalues")
    return tau


DISTINCT_GAP = 1e-9  # float tolerance for "equal" eigenvalues (alternative readings only, no bound)


def _distinct_mask(lam: np.ndarray, sel: np.ndarray) -> np.ndarray:
    """Mask of the distinct values among the selected entries of each sorted row.

    ``sel`` must select a contiguous range of each (ascending) row, as the sign masks do; an entry is
    kept if it is selected and it starts the range or exceeds its predecessor by more than DISTINCT_GAP.
    """
    new = np.ones_like(sel)
    new[:, 1:] = ~sel[:, :-1] | (np.diff(lam, axis=1) > DISTINCT_GAP)
    return sel & new


def _masked_var(lam: np.ndarray, keep: np.ndarray) -> np.ndarray:
    """Population variance of the kept entries of each row (NaN for an empty row)."""
    k = keep.sum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        mean = np.where(keep, lam, 0.0).sum(axis=1) / k
        return np.where(keep, (lam - mean[:, None]) ** 2, 0.0).sum(axis=1) / k


def _randic(b: Batch) -> np.ndarray:
    d = b.deg.astype(np.float64)
    with np.errstate(divide="ignore"):
        inv = np.where(d > 0, 1.0 / np.sqrt(d), 0.0)
    return np.einsum("bij,bi,bj->b", b.af, inv, inv) / 2.0


def _lap_var_scaled(b: Batch) -> np.ndarray:
    """n^2 var(Lambda(L)) = n (M1 + 2m) - 4 m^2, an exact integer."""
    m1 = (b.deg**2).sum(axis=1)
    return b.n * (m1 + 2 * b.m) - 4 * b.m**2


def _lap_dev(b: Batch) -> np.ndarray:
    return np.sqrt(_lap_var_scaled(b).astype(np.float64)) / b.n


def _lap_dev_sample(b: Batch) -> np.ndarray:
    return np.sqrt(_lap_var_scaled(b).astype(np.float64) / (b.n * (b.n - 1)))


def _lap_dev_distinct(b: Batch) -> np.ndarray:
    lam = b.lap_eigs
    return np.sqrt(_masked_var(lam, _distinct_mask(lam, np.ones(lam.shape, dtype=bool))))


def _neg_norm(b: Batch) -> np.ndarray:
    lam = b.adj_eigs
    return np.sqrt(np.where(lam < 0, lam * lam, 0.0).sum(axis=1))


def _neg_norm_distinct(b: Batch) -> np.ndarray:
    lam = b.adj_eigs
    keep = _distinct_mask(lam, lam < -zero_threshold(b.n))
    return np.sqrt(np.where(keep, lam * lam, 0.0).sum(axis=1))


def _pos_var(b: Batch) -> np.ndarray:
    tau = zero_threshold(b.n)
    lam = b.adj_eigs
    pos = lam > tau
    k = pos.sum(axis=1)
    s1 = np.where(pos, lam, 0.0).sum(axis=1)
    mean = np.divide(s1, k, out=np.full(len(k), np.nan), where=k > 0)
    dev2 = np.where(pos, (lam - mean[:, None]) ** 2, 0.0).sum(axis=1)
    return np.divide(dev2, k, out=np.full(len(k), np.nan), where=k > 0)


def _pos_var_distinct(b: Batch) -> np.ndarray:
    lam = b.adj_eigs
    return _masked_var(lam, _distinct_mask(lam, lam > zero_threshold(b.n)))


def _size_over_avg_dist(b: Batch) -> np.ndarray:
    w = b.wiener
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(w > 0, b.m * b.n * (b.n - 1) / (2.0 * w), np.nan)


@dataclass(frozen=True)
class BatchInvariant:
    fn: Callable[[Batch], np.ndarray]
    # a priori bound on |float - exact| for n vertices, or None if no rigorous bound exists
    err: Callable[[int], float] | None
    # bound on |value| (for the rounding of the final combination)
    mag: Callable[[int], float]


def _err_randic(n: int) -> float:
    # m <= n(n-1)/2 terms in [0, 1], each with relative error <= 4u (sqrt, divisions, products),
    # summed (einsum order unknown: bound n^2 u per term magnitude) -> generous bound
    m = n * (n - 1) / 2
    return m * 4 * U + 2 * n * n * U * (n / 2)


def _err_neg_norm(n: int) -> float:
    # f(x) = x^2 [x < 0] is 2(n-1)-Lipschitz on [-(n-1), n-1]; n eigenvalues; squaring/summing
    # rounding <= 4 n^3 u; s >= 1 whenever there is an edge (lambda_min <= -1), so the square root
    # does not amplify; edgeless: all eigenvalues within delta of 0, giving <= sqrt(n) delta.
    d = delta_adj(n)
    ds = n * 2 * (n - 1) * d + n * d * d + 4 * n**3 * U
    return max(ds, np.sqrt(n) * d) + n * U


def _err_pos_var(n: int) -> float:
    # with exact sign classification, var is a smooth function of k <= n eigenvalues in
    # [0, n-1]: |d var / d lambda_i| <= 2(n-1)/k  ->  2(n-1) delta (+ second order), plus rounding
    d = delta_adj(n)
    return 2 * (n - 1) * d + 2 * d * d + 8 * n * (n - 1) ** 2 * U


INVARIANTS: dict[str, BatchInvariant] = {
    "randic": BatchInvariant(_randic, _err_randic, lambda n: n / 2),
    "laplacian_deviation": BatchInvariant(_lap_dev, lambda n: 4 * n * U, lambda n: float(n)),
    "laplacian_deviation_sample": BatchInvariant(_lap_dev_sample, lambda n: 6 * n * U, lambda n: float(n)),
    "laplacian_deviation_distinct": BatchInvariant(_lap_dev_distinct, None, lambda n: float(n)),
    "adjacency_negative_norm": BatchInvariant(_neg_norm, _err_neg_norm, lambda n: float(n)),
    "adjacency_negative_norm_distinct": BatchInvariant(_neg_norm_distinct, None, lambda n: float(n)),
    "adjacency_positive_variance": BatchInvariant(_pos_var, _err_pos_var, lambda n: float((n - 1) ** 2)),
    "adjacency_positive_variance_distinct": BatchInvariant(_pos_var_distinct, None, lambda n: float((n - 1) ** 2)),
    "size_over_average_distance": BatchInvariant(_size_over_avg_dist, lambda n: 2 * n * n * U, lambda n: n * n / 2),
}


# --------------------------------------------------------------------------- #
# Expression evaluation over batches, with error propagation
# --------------------------------------------------------------------------- #


def evaluate(expr: Expr, b: Batch) -> np.ndarray:
    if isinstance(expr, Var):
        return INVARIANTS[expr.name].fn(b)
    if isinstance(expr, Const):
        return np.full(b.a.shape[0], float(expr.value))
    if isinstance(expr, Neg):
        return -evaluate(expr.x, b)
    if isinstance(expr, Add):
        return evaluate(expr.a, b) + evaluate(expr.b, b)
    if isinstance(expr, Sub):
        return evaluate(expr.a, b) - evaluate(expr.b, b)
    raise TypeError(f"unsupported expression node in the batch search: {expr!r}")


def error_bound(expr: Expr, n: int) -> tuple[float, float] | None:
    """(absolute error bound, magnitude bound) of the float value, or None if not rigorous."""
    if isinstance(expr, Var):
        inv = INVARIANTS[expr.name]
        return None if inv.err is None else (inv.err(n), inv.mag(n))
    if isinstance(expr, Const):
        v = abs(float(expr.value))
        return v * U, v
    if isinstance(expr, Neg):
        return error_bound(expr.x, n)
    if isinstance(expr, (Add, Sub)):
        ea, eb = error_bound(expr.a, n), error_bound(expr.b, n)
        if ea is None or eb is None:
            return None
        mag = ea[1] + eb[1]
        return ea[0] + eb[0] + U * mag, mag
    if isinstance(expr, Mul):
        return None
    raise TypeError(f"not an expression node: {expr!r}")


def epsilon(expr: Expr, n: int) -> float | None:
    """Rigorous filter threshold for a margin expression, or None if no bound exists."""
    eb = error_bound(expr, n)
    return None if eb is None else SAFETY_FACTOR * eb[0]


# --------------------------------------------------------------------------- #
# Worker
# --------------------------------------------------------------------------- #


@dataclass
class ReadingStats:
    candidates: list[tuple[float, str]] = field(default_factory=list)  # (float margin, graph6)
    smallest: list[tuple[float, str]] = field(default_factory=list)  # k smallest margins >= threshold
    n_nan: int = 0


@dataclass
class ShardResult:
    n: int
    res: int
    mod: int
    count: int = 0
    readings: dict[str, ReadingStats] = field(default_factory=dict)
    seconds: float = 0.0


@dataclass
class MultiShardResult:
    """One geng stream evaluated against several conjectures (each graph generated and parsed once)."""

    n: int
    res: int
    mod: int
    geng_connected: bool  # True: geng -c (connected graphs only); False: all graphs
    count: int = 0  # graphs generated by geng
    count_connected: int | None = None  # connected graphs among them (None if not needed)
    conj: dict[str, dict[str, ReadingStats]] = field(default_factory=dict)  # conj id -> reading -> stats
    seconds: float = 0.0

    def class_count(self, conj: Conjecture) -> int:
        """Number of generated graphs in the conjecture's graph class."""
        if requires_connected(conj) and not self.geng_connected:
            assert self.count_connected is not None
            return self.count_connected
        return self.count


def requires_connected(conj: Conjecture) -> bool:
    return any(p.name == "connected" for p in conj.preconditions)


_SUPPORTED_PRECONDITIONS = {"connected", "n_min"}


def _check_supported(conj: Conjecture, n: int) -> None:
    names = {p.name for p in conj.preconditions}
    if names - _SUPPORTED_PRECONDITIONS or any(r.preconditions for r in conj.readings):
        raise ValueError(f"{conj.id}: preconditions beyond connected/n_min are not supported by the graph search")
    for p in conj.preconditions:
        if p.name == "n_min" and n < (p.arg or 0):
            raise ValueError(f"{conj.id}: n = {n} is below n_min = {p.arg}")


def _encode_g6(a: np.ndarray) -> str:
    n = a.shape[0]
    r, c = _g6_index(n)
    bits = a[r, c].astype(np.uint8)
    pad = (-len(bits)) % 6
    bits = np.concatenate((bits, np.zeros(pad, dtype=np.uint8))).reshape(-1, 6)
    vals = bits @ (1 << np.arange(5, -1, -1))
    return chr(63 + n) + "".join(chr(63 + int(v)) for v in vals)


def run_shard(conj: Conjecture, n: int, connected: bool, res: int, mod: int, keep: int = 5,
              batch: int = 20000) -> ShardResult:
    """Single conjecture; ``connected`` selects geng -c (must match the conjecture's class)."""
    if connected != requires_connected(conj):
        raise ValueError(f"{conj.id}: connected={connected} does not match the conjecture's graph class")
    m = run_shard_multi([conj], n, res, mod, keep=keep, batch=batch)
    return ShardResult(n, res, mod, count=m.class_count(conj), readings=m.conj[conj.id], seconds=m.seconds)


def run_shard_multi(conjs: list[Conjecture], n: int, res: int, mod: int, keep: int = 5,
                    batch: int = 20000) -> MultiShardResult:
    """Generate the graphs once and evaluate every reading of every conjecture on each batch.

    geng -c is used only if every conjecture is restricted to connected graphs; otherwise all graphs
    are generated and, for conjectures restricted to connected graphs, the disconnected ones are
    masked out by an exact BFS (Batch.wiener == -1). The eigenvalues of a batch are computed once and
    shared by all conjectures (Batch cache).
    """
    t0 = time.perf_counter()
    if len({c.id for c in conjs}) != len(conjs):
        raise ValueError("duplicate conjecture")
    for c in conjs:
        _check_supported(c, n)
    need_conn = {c.id: requires_connected(c) for c in conjs}
    geng_connected = all(need_conn.values())
    mask_needed = any(need_conn.values()) and not geng_connected
    out = MultiShardResult(n, res, mod, geng_connected, count_connected=0 if mask_needed else None,
                           conj={c.id: {r.name: ReadingStats() for r in c.readings} for c in conjs})
    margins = {(c.id, r.name): r.inequality.margin() for c in conjs for r in c.readings}
    thresholds = {k: (epsilon(e, n) or NONRIGOROUS_THRESHOLD) for k, e in margins.items()}
    heaps: dict[tuple[str, str], list[tuple[float, str]]] = {k: [] for k in margins}
    width = 1 + (n * (n - 1) // 2 + 5) // 6 + 1
    cmd = [geng(), "-q"] + (["-c"] if geng_connected else []) + [str(n), f"{res}/{mod}"]

    def process(a: np.ndarray) -> None:
        bt = Batch(a)
        out.count += len(a)
        conn = None
        if mask_needed:
            conn = bt.wiener >= 0
            out.count_connected += int(conn.sum())
        for (cid, name), expr in margins.items():
            mg = evaluate(expr, bt)
            in_class = conn if (conn is not None and need_conn[cid]) else np.ones(len(a), dtype=bool)
            st = out.conj[cid][name]
            bad = ~np.isfinite(mg) & in_class
            st.n_nan += int(bad.sum())
            for i in np.flatnonzero(bad | ((mg < thresholds[(cid, name)]) & in_class)):
                st.candidates.append((float(mg[i]), _encode_g6(a[i])))
            # smallest margins among NON-candidates: how close graphs come that are not (near-)equality cases
            fin = np.flatnonzero(in_class & np.isfinite(mg) & (mg >= thresholds[(cid, name)]))
            if fin.size:
                for i in fin[np.argsort(mg[fin])[:keep]]:
                    item = (-float(mg[i]), _encode_g6(a[i]))
                    h = heaps[(cid, name)]
                    if len(h) < keep:
                        heapq.heappush(h, item)
                    elif item[0] > h[0][0]:
                        heapq.heapreplace(h, item)

    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        assert proc.stdout is not None
        rest = b""
        while True:
            chunk = proc.stdout.read(CHUNK_BYTES)
            if not chunk:
                break
            data = rest + chunk
            cut = (len(data) // width) * width
            rest = data[cut:]
            arr = parse_graph6_batch(data[:cut], n) if cut else None
            if arr is not None:
                for s in range(0, len(arr), batch):
                    process(arr[s : s + batch])
        if rest:
            raise RuntimeError("trailing partial graph6 line from geng")
    if proc.returncode:
        raise RuntimeError(f"{cmd} exited with {proc.returncode}")
    for (cid, name), h in heaps.items():
        out.conj[cid][name].smallest = sorted((-m, g) for m, g in h)
    out.seconds = time.perf_counter() - t0
    return out
