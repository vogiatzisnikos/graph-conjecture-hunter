"""Command line interface.

    python -m verify FILE.g6 [FILE.g6 ...] --conjecture ID [--reading NAME ...] [--write] [--outdir DIR] [--json]
    python -m verify --all [--outdir DIR]

Exit code 0: every input graph is a verified counterexample in at least one checked reading
(with ``--all``: every stored counterexample is re-confirmed in all readings recorded in its JSON).
Exit code 1: otherwise. Exit code 2: usage or input error.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import conjectures
from verify import report
from verify.core import Status, verify
from verify.graph import Graph
from verify.graph6 import Graph6Error


def _read_graphs(path: Path) -> list[Graph]:
    graphs = []
    for line in path.read_text().splitlines():
        if line.strip():
            graphs.append(Graph.from_graph6(line))
    if not graphs:
        raise Graph6Error(f"{path}: no graph found")
    return graphs


def _print_result(path: str, result, as_json: bool) -> None:
    if as_json:
        print(json.dumps(report.to_dict(result), indent=2, ensure_ascii=False))
        return
    g = result.graph
    print(f"{path}: {result.conjecture.id}  n={g.n} m={g.m}  graph6={g.to_graph6()}")
    for p in result.preconditions:
        print(f"  precondition {p.name}{'' if p.arg is None else '=' + str(p.arg)}: {'ok' if p.ok else 'FAILED'}")
    for r in result.readings:
        m = "-" if r.margin is None else ("0 (exact)" if r.margin_exactly_zero else r.margin.str(15, radius=True))
        own = ", ".join(f"{p.name}={p.arg}:{'ok' if p.ok else 'FAILED'}" for p in r.preconditions)
        print(f"  reading {r.reading:<14} {r.status.value:<20} prec={r.precision}  margin={m}  {own}")


def _run_files(args) -> int:
    conj = conjectures.get(args.conjecture)
    all_ok = True
    for f in args.files:
        for g in _read_graphs(Path(f)):
            res = verify(g, conj, readings=args.reading)
            _print_result(f, res, args.json)
            if res.is_counterexample:
                if args.write:
                    for p in report.write_counterexample(res, Path(args.outdir)):
                        print(f"  wrote {p}", file=sys.stderr)
            else:
                all_ok = False
    return 0 if all_ok else 1


def _run_all(args) -> int:
    root = Path(args.outdir)
    files = sorted(root.glob("*/*.g6"))
    if not files:
        print(f"no stored counterexamples under {root}/", file=sys.stderr)
        return 1
    all_ok = True
    for f in files:
        conj = conjectures.get(f.parent.name)
        recorded_path = f.with_name(f.stem + ".verification.json")
        recorded = json.loads(recorded_path.read_text()) if recorded_path.exists() else None
        expected = set(recorded["counterexample_readings"]) if recorded else set()
        for g in _read_graphs(f):
            res = verify(g, conj)
            _print_result(str(f), res, False)
            confirmed = {r.reading for r in res.readings if r.status is Status.COUNTEREXAMPLE}
            if not confirmed:
                print("  NOT CONFIRMED", file=sys.stderr)
                all_ok = False
            elif recorded is None:
                print(f"  WARNING: missing {recorded_path.name}", file=sys.stderr)
                all_ok = False
            elif not expected <= confirmed:
                print(f"  MISMATCH: recorded {sorted(expected)}, confirmed {sorted(confirmed)}", file=sys.stderr)
                all_ok = False
    return 0 if all_ok else 1


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m verify", description=__doc__.split("\n\n")[0])
    ap.add_argument("files", nargs="*", help="graph6 files (one graph per line)")
    ap.add_argument("--conjecture", help=f"one of {sorted(conjectures.REGISTRY)}")
    ap.add_argument("--reading", action="append", help="restrict to reading(s); default: all")
    ap.add_argument("--write", action="store_true", help="store confirmed counterexamples in --outdir")
    ap.add_argument("--outdir", default="counterexamples")
    ap.add_argument("--json", action="store_true", help="print the full JSON report")
    ap.add_argument("--all", action="store_true", help="re-verify every stored counterexample in --outdir")
    args = ap.parse_args(argv)
    try:
        if args.all:
            if args.files or args.conjecture:
                ap.error("--all takes no files and no --conjecture")
            return _run_all(args)
        if not args.files or not args.conjecture:
            ap.error("need graph6 file(s) and --conjecture (or --all)")
        return _run_files(args)
    except (Graph6Error, KeyError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
