"""Complete search over all (connected) graphs for a sweep candidate: float filter + exact verification.

    python -m pipeline.complete_graphs graffiti_129 --n-min 2 --n-max 10 [--workers 10]

For the PRIMARY reading (the first in the conjecture file) a claim "no counterexample among all
graphs of the class with n vertices" is written only if
  1. the number of generated graphs equals OEIS A000088(n) (all graphs) or A001349(n) (connected),
  2. the reading has a rigorous float error bound (search/complete_graphs.py, RIGOR.md section 2) and
     every graph with float margin < epsilon was verified exactly by verify/, none being a
     COUNTEREXAMPLE or UNDECIDED.
Alternative readings are evaluated as well, but never yield a claim. Exactly verified violations of an
alternative reading are "reading findings": recorded in the results file, never stored as counterexamples.
"""

from __future__ import annotations

import os

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_var, "1")

import argparse  # noqa: E402
import datetime as dt  # noqa: E402
import json  # noqa: E402
import platform  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

import conjectures  # noqa: E402
from search import complete_graphs as cg  # noqa: E402
from verify import report  # noqa: E402
from verify.core import Status, verify  # noqa: E402
from verify.graph import Graph  # noqa: E402

RESULTS = Path("results")
MAX_EXACT_ALTERNATIVE = 25  # exact checks per n for an alternative reading (smallest float margins first)


def _shard(args):
    cid, n, connected, res, mod = args
    return cg.run_shard(conjectures.get(cid), n, connected, res, mod)


def _class_connected(conj) -> bool:
    return any(p.name == "connected" for p in conj.preconditions)


def run_n(cid: str, n: int, workers: int, shards_per_worker: int, cx_dir: Path) -> dict:
    conj = conjectures.get(cid)
    connected = _class_connected(conj)
    mod = max(1, workers * shards_per_worker) if n >= 9 else 1
    t0 = time.perf_counter()
    if mod == 1:
        shards = [cg.run_shard(conj, n, connected, 0, 1)]
    else:
        with ProcessPoolExecutor(max_workers=workers) as ex:
            shards = list(ex.map(_shard, [(cid, n, connected, r, mod) for r in range(mod)]))
    t_float = time.perf_counter() - t0

    count = sum(s.count for s in shards)
    expected = (cg.A001349 if connected else cg.A000088).get(n)
    primary = conj.readings[0].name
    t1 = time.perf_counter()
    per_reading = {}
    for reading in conj.readings:
        name = reading.name
        eps = cg.epsilon(reading.inequality.margin(), n)
        cands = sorted(c for s in shards for c in s.readings[name].candidates)
        smallest = sorted(c for s in shards for c in s.readings[name].smallest)[:5]
        is_primary = name == primary
        to_check = cands if is_primary else cands[:MAX_EXACT_ALTERNATIVE]
        statuses: dict[str, int] = {}
        verified = []
        violations = []
        for fm, g6 in to_check + smallest:
            kind = "candidate" if (fm, g6) in to_check else "smallest_noncandidate"
            res = verify(Graph.from_graph6(g6), conj, readings=[name])
            r = res.readings[0]
            if kind == "candidate":
                statuses[r.status.value] = statuses.get(r.status.value, 0) + 1
            verified.append(
                {
                    "graph6": g6,
                    "float_margin": fm,
                    "status": r.status.value,
                    "exact_margin": None
                    if r.margin is None
                    else ("0 (exact)" if r.margin_exactly_zero else r.margin.str(20, radius=True)),
                    "kind": kind,
                }
            )
            if r.status is Status.COUNTEREXAMPLE:
                violations.append(g6)
                if is_primary:
                    report.write_counterexample(res, cx_dir)
        cand_statuses = [v["status"] for v in verified if v["kind"] == "candidate"]
        rigorous = eps is not None
        claim = (
            is_primary
            and rigorous
            and count == expected
            and all(s == "HOLDS" for s in cand_statuses)
            and len(cand_statuses) == len(cands)
        )
        per_reading[name] = {
            "primary": is_primary,
            "rigorous_bound": rigorous,
            "epsilon": eps,
            "float_candidates": len(cands),
            "float_violations": sum(1 for fm, _ in cands if fm < 0),
            "exactly_checked_candidates": len(cand_statuses),
            "candidate_statuses": statuses,
            "verified_violations": violations,
            # smallest margin among graphs that were NOT filter candidates (equality cases are candidates)
            "smallest_float_margin": smallest[0][0] if smallest else None,
            "smallest_graph6": smallest[0][1] if smallest else None,
            "smallest_exact_margin": next(
                (v["exact_margin"] for v in verified if v["kind"] != "candidate" and v["graph6"] == smallest[0][1]), None
            )
            if smallest
            else None,
            "exact_zero_candidates": sum(1 for v in verified if v["kind"] == "candidate" and v["exact_margin"] == "0 (exact)"),
            "verified": verified[:60],
            "claim_no_counterexample": claim,
            "nan_margins": sum(s.readings[name].n_nan for s in shards),
        }
    t_exact = time.perf_counter() - t1
    return {
        "conjecture": cid,
        "n": n,
        "graph_class": "connected graphs" if connected else "all graphs",
        "graphs_generated": count,
        "oeis": "A001349" if connected else "A000088",
        "oeis_count": expected,
        "count_matches_oeis": count == expected,
        "readings": per_reading,
        "seconds_float": round(t_float, 3),
        "seconds_exact": round(t_exact, 3),
        "workers": workers if mod > 1 else 1,
        "shards": mod,
        "geng": cg.geng(),
        "numpy": np.__version__,
        "python": platform.python_version(),
        "timestamp_utc": dt.datetime.now(dt.UTC).isoformat(timespec="seconds"),
    }


def paths(cid: str) -> tuple[Path, Path]:
    return RESULTS / f"{cid}_complete.jsonl", RESULTS / f"{cid}_complete.md"


def load_records(cid: str) -> dict[int, dict]:
    jsonl, _ = paths(cid)
    if not jsonl.exists():
        return {}
    return {r["n"]: r for r in (json.loads(x) for x in jsonl.read_text().splitlines() if x.strip())}


def write_records(cid: str, records: dict[int, dict]) -> None:
    jsonl, table = paths(cid)
    jsonl.parent.mkdir(parents=True, exist_ok=True)
    jsonl.write_text("".join(json.dumps(records[n]) + "\n" for n in sorted(records)))
    conj = conjectures.get(cid)
    lines = [
        f"# {conj.title}: complete search",
        "",
        "Generated by `python -m pipeline.complete_graphs`. 'no counterexample' is claimed only for the",
        "primary reading, only if the graph count matches OEIS and every graph with float margin < ε(n) was",
        "verified exactly (RIGOR.md, section 2). Alternative readings never yield a claim.",
        "",
        "| n | class | graphs | = OEIS | reading | ε(n) | exactly checked | float violations | verified violations "
        "| exact-zero cases | smallest other margin (exact) | graph6 | time (s) | no counterexample |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for n in sorted(records):
        r = records[n]
        for name, x in r["readings"].items():
            eps = f"{x['epsilon']:.1e}" if x["epsilon"] is not None else "none (no bound)"
            claim = ("**yes**" if x["claim_no_counterexample"] else "**NO**") if x["primary"] else "n/a (alternative)"
            lines.append(
                f"| {n} | {r['graph_class']} | {r['graphs_generated']:,} | {'yes' if r['count_matches_oeis'] else '**NO**'} "
                f"| {name}{' (primary)' if x['primary'] else ''} | {eps} | {x['exactly_checked_candidates']} "
                f"| {x['float_violations']} | {len(x['verified_violations'])} | {x['exact_zero_candidates']} "
                f"| `{x['smallest_exact_margin']}` "
                f"| `{x['smallest_graph6']}` | {r['seconds_float'] + r['seconds_exact']:.1f} | {claim} |"
            )
    table.write_text("\n".join(lines) + "\n")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m pipeline.complete_graphs")
    ap.add_argument("conjecture")
    ap.add_argument("--n-min", type=int, required=True)
    ap.add_argument("--n-max", type=int, required=True)
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 2))
    ap.add_argument("--shards-per-worker", type=int, default=4)
    ap.add_argument("--cx-dir", default="counterexamples")
    args = ap.parse_args(argv)
    conj = conjectures.get(args.conjecture)
    if conj.status != "sweep-candidate":
        ap.error("pipeline.complete_graphs is for sweep candidates")
    records = load_records(conj.id)
    ok = True
    for n in range(args.n_min, args.n_max + 1):
        rec = run_n(conj.id, n, args.workers, args.shards_per_worker, Path(args.cx_dir))
        records[n] = rec
        write_records(conj.id, records)
        prim = rec["readings"][conj.readings[0].name]
        ok &= prim["claim_no_counterexample"]
        alt = {k: (v["float_violations"], len(v["verified_violations"])) for k, v in rec["readings"].items() if not v["primary"]}
        print(
            f"{conj.id} n={n:2d} graphs={rec['graphs_generated']:>11,} OEIS={'ok' if rec['count_matches_oeis'] else 'MISMATCH'} "
            f"primary: checked={prim['exactly_checked_candidates']} statuses={prim['candidate_statuses']} "
            f"min={prim['smallest_exact_margin']} claim={'yes' if prim['claim_no_counterexample'] else 'NO'} "
            f"| alt (float viol, verified viol)={alt} t={rec['seconds_float'] + rec['seconds_exact']:.1f}s",
            flush=True,
        )
        if prim["verified_violations"]:
            print(f"  !!! VERIFIED COUNTEREXAMPLE(S), primary reading: {prim['verified_violations']}", flush=True)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
