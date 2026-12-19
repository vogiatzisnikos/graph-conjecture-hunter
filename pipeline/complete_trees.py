"""Complete search for the main target: every tree on n vertices, float filter + exact verification.

    python -m pipeline.complete_trees --n-min 4 --n-max 18 [--workers 10] [--shards-per-worker 4]

A claim "no counterexample among all trees with n vertices" is written for n only if
  1. the number of generated trees equals OEIS A000055(n),
  2. every tree with float margin < epsilon(n) (rigorous bound, RIGOR.md) was verified exactly
     by verify/ and none is a COUNTEREXAMPLE or UNDECIDED.
Results: results/radenkovic_gutman_complete.jsonl (one record per n) and a Markdown table.
"""

from __future__ import annotations

import os

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_var, "1")  # one BLAS thread per process; we parallelise over shards

import argparse  # noqa: E402
import datetime as dt  # noqa: E402
import json  # noqa: E402
import platform  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

from conjectures import RADENKOVIC_GUTMAN  # noqa: E402
from search import complete_trees as ct  # noqa: E402
from verify import report  # noqa: E402
from verify.core import Status, verify  # noqa: E402
from verify.graph import Graph  # noqa: E402

RESULTS = Path("results")
JSONL = RESULTS / "radenkovic_gutman_complete.jsonl"
TABLE = RESULTS / "radenkovic_gutman_complete.md"


def _shard(args: tuple[int, int, int, float]) -> ct.ShardResult:
    return ct.run_shard(*args)


def _exact(n: int, parent: list[int]):
    g = Graph.from_edges(n, ct.parents_to_edges(np.array(parent)))
    return g, verify(g, RADENKOVIC_GUTMAN).readings[0]


def run_n(n: int, workers: int, shards_per_worker: int, outdir: Path) -> dict:
    eps = ct.epsilon(n)
    mod = max(1, workers * shards_per_worker) if n >= 12 else 1
    t0 = time.perf_counter()
    if mod == 1:
        shards = [ct.run_shard(n, 0, 1, eps)]
    else:
        with ProcessPoolExecutor(max_workers=workers) as ex:
            shards = list(ex.map(_shard, [(n, r, mod, eps) for r in range(mod)]))
    t_float = time.perf_counter() - t0

    count = sum(s.count for s in shards)
    candidates = [c for s in shards for c in s.candidates]
    smallest = sorted(c for s in shards for c in s.smallest)[:5]

    # exact verification: all filter candidates, plus the 5 smallest non-path trees (cheap, for the log)
    t1 = time.perf_counter()
    verified = []
    counterexamples = []
    undecided = 0
    seen = set()
    for kind, items in (("candidate", candidates), ("smallest_nonpath", smallest)):
        for fm, parent in items:
            g, r = _exact(n, parent)
            if (kind, g.to_graph6()) in seen:
                continue
            seen.add((kind, g.to_graph6()))
            exact_mid = 0.0 if r.margin_exactly_zero else float(r.margin.mid())
            verified.append(
                {
                    "kind": kind,
                    "graph6": g.to_graph6(),
                    "float_margin": fm,
                    "status": r.status.value,
                    "exact_margin": "0 (exact)" if r.margin_exactly_zero else r.margin.str(20, radius=True),
                    "float_minus_exact": fm - exact_mid,
                    "precision_bits": r.precision,
                }
            )
            if r.status is Status.COUNTEREXAMPLE:
                res = verify(g, RADENKOVIC_GUTMAN)
                report.write_counterexample(res, outdir)
                counterexamples.append(g.to_graph6())
            elif r.status is Status.UNDECIDED and kind == "candidate":
                undecided += 1
    t_exact = time.perf_counter() - t1

    expected = ct.A000055.get(n)
    n_candidates = len([v for v in verified if v["kind"] == "candidate"])
    claim_ok = (
        expected is not None
        and count == expected
        and not counterexamples
        and undecided == 0
        and all(v["status"] == "HOLDS" for v in verified if v["kind"] == "candidate")
    )
    min_entry = next((v for v in verified if v["kind"] == "smallest_nonpath"), None)
    max_float_err = max((abs(v["float_minus_exact"]) for v in verified), default=0.0)
    return {
        "n": n,
        "trees_generated": count,
        "a000055": expected,
        "count_matches_a000055": count == expected,
        "epsilon": eps,
        "candidates_below_epsilon": n_candidates,
        "candidates_all_hold_exactly": all(v["status"] == "HOLDS" for v in verified if v["kind"] == "candidate"),
        "counterexamples": counterexamples,
        "undecided": undecided,
        "min_nonpath_margin_exact": min_entry["exact_margin"] if min_entry else None,
        "min_nonpath_tree_graph6": min_entry["graph6"] if min_entry else None,
        "max_observed_float_error": max_float_err,
        "observed_error_over_epsilon": max_float_err / eps,
        "verified": verified,
        "claim_no_counterexample": claim_ok,
        "seconds_float": round(t_float, 3),
        "seconds_exact": round(t_exact, 3),
        "workers": workers if mod > 1 else 1,
        "shards": mod,
        "gentreeg": ct.gentreeg(),
        "numpy": np.__version__,
        "python": platform.python_version(),
        "timestamp_utc": dt.datetime.now(dt.UTC).isoformat(timespec="seconds"),
    }


def load_records(path: Path = JSONL) -> dict[int, dict]:
    if not path.exists():
        return {}
    recs = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    return {r["n"]: r for r in recs}


def write_records(records: dict[int, dict], jsonl: Path = JSONL, table: Path = TABLE) -> None:
    jsonl.parent.mkdir(parents=True, exist_ok=True)
    jsonl.write_text("".join(json.dumps(records[n]) + "\n" for n in sorted(records)))
    lines = [
        "# Radenković–Gutman: complete search over all trees",
        "",
        "Generated by `python -m pipeline.complete_trees`. A row's claim is 'yes' only if the tree count matches",
        "OEIS A000055 and every tree with float margin < ε(n) was verified exactly (RIGOR.md).",
        "",
        "| n | trees | = A000055 | ε(n) | exactly verified candidates | smallest non-path margin (exact) | tree (graph6) "
        "| max float err / ε | time (s) | no counterexample |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for n in sorted(records):
        r = records[n]
        lines.append(
            f"| {n} | {r['trees_generated']:,} | {'yes' if r['count_matches_a000055'] else '**NO**'} "
            f"| {r['epsilon']:.2e} | {r['candidates_below_epsilon']} | `{r['min_nonpath_margin_exact']}` "
            f"| `{r['min_nonpath_tree_graph6']}` | {r['observed_error_over_epsilon']:.1e} "
            f"| {r['seconds_float'] + r['seconds_exact']:.1f} | {'**yes**' if r['claim_no_counterexample'] else '**NO**'} |"
        )
    table.write_text("\n".join(lines) + "\n")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m pipeline.complete_trees")
    ap.add_argument("--n-min", type=int, required=True)
    ap.add_argument("--n-max", type=int, required=True)
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 2))
    ap.add_argument("--shards-per-worker", type=int, default=4)
    ap.add_argument("--outdir", default="counterexamples")
    args = ap.parse_args(argv)
    if args.n_min < 4:
        ap.error("the conjecture's precondition is n >= 4")
    records = load_records()
    ok = True
    for n in range(args.n_min, args.n_max + 1):
        rec = run_n(n, args.workers, args.shards_per_worker, Path(args.outdir))
        records[n] = rec
        write_records(records)
        ok &= rec["claim_no_counterexample"]
        print(
            f"n={n:2d} trees={rec['trees_generated']:>12,} A000055={'ok' if rec['count_matches_a000055'] else 'MISMATCH'} "
            f"eps={rec['epsilon']:.1e} candidates={rec['candidates_below_epsilon']} "
            f"min_nonpath={rec['min_nonpath_margin_exact']} err/eps={rec['observed_error_over_epsilon']:.1e} "
            f"t={rec['seconds_float'] + rec['seconds_exact']:.1f}s claim={'yes' if rec['claim_no_counterexample'] else 'NO'}",
            flush=True,
        )
        if rec["counterexamples"]:
            print(f"  !!! COUNTEREXAMPLE(S) VERIFIED: {rec['counterexamples']}", flush=True)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
