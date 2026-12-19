"""Serialisation of verification results (JSON + Markdown) and storage of confirmed counterexamples."""

from __future__ import annotations

import datetime as _dt
import json
import platform
import sys
from decimal import ROUND_CEILING, ROUND_FLOOR, Context, Decimal
from fractions import Fraction
from pathlib import Path

import flint
from flint import arb

from verify import __version__
from verify.core import Status, VerificationResult
from verify.spectral import arb_to_fraction_bounds


def _directed(fr: Fraction, rounding: str, digits: int = 30) -> str:
    c = Context(prec=digits, rounding=rounding)
    return str(c.divide(Decimal(fr.numerator), Decimal(fr.denominator)))


def arb_json(x: arb) -> dict:
    """Exact ball (mid/rad as mantissa*2^exponent) plus directed-rounded decimal bounds."""
    lo, hi = arb_to_fraction_bounds(x)
    mm, me = x.mid().man_exp()
    rm, re_ = x.rad().man_exp()
    return {
        "ball": x.str(30, radius=True),
        "lower_bound": _directed(lo, ROUND_FLOOR),
        "upper_bound": _directed(hi, ROUND_CEILING),
        "exact_mid": {"mantissa": str(mm), "exponent": str(me)},
        "exact_rad": {"mantissa": str(rm), "exponent": str(re_)},
    }


def software_versions() -> dict:
    return {
        "verify": __version__,
        "python": sys.version.split()[0],
        "python_flint": flint.__version__,
        "flint": getattr(flint, "__FLINT_VERSION__", "unknown"),
        "platform": platform.platform(),
    }


def to_dict(result: VerificationResult) -> dict:
    g, c = result.graph, result.conjecture
    return {
        "conjecture": {
            "id": c.id,
            "title": c.title,
            "status": c.status,
            "sources": [{"citation": s.citation, "url": s.url, "location": s.location} for s in c.sources],
            "interpretation_notes": list(c.interpretation_notes),
        },
        "graph": {
            "graph6": g.to_graph6(),
            "digest_sha256_16": g.digest(),
            "n": g.n,
            "m": g.m,
            "edges": [list(e) for e in g.edges],
        },
        "preconditions": [
            {"name": p.name, "arg": p.arg, "ok": p.ok, "details": p.details} for p in result.preconditions
        ],
        "readings": [
            {
                "reading": r.reading,
                "inequality": r.inequality,
                "margin_definition": "RHS - LHS (normalised: margin < 0 <=> violation)",
                "status": r.status.value,
                "reading_preconditions": [
                    {"name": p.name, "arg": p.arg, "ok": p.ok, "details": p.details} for p in r.preconditions
                ],
                "precision_bits": r.precision,
                "margin": arb_json(r.margin) if r.margin is not None else None,
                "margin_exactly_zero": r.margin_exactly_zero,
                "invariants": {
                    name: {"value": arb_json(v.ball), "detail": v.detail} for name, v in r.values.items()
                },
                "attempts": r.attempts,
            }
            for r in result.readings
        ],
        "counterexample_readings": result.counterexample_readings,
        "software": software_versions(),
        "timestamp_utc": _dt.datetime.now(_dt.UTC).isoformat(timespec="seconds"),
    }


def to_markdown(result: VerificationResult) -> str:
    g, c = result.graph, result.conjecture
    lines = [
        f"# Verification: {c.id} / `{g.to_graph6()}`",
        "",
        f"**Conjecture:** {c.title}",
        "",
        f"**Graph:** n = {g.n}, m = {g.m}, graph6 `{g.to_graph6()}`",
        "",
        "## Common preconditions (exact)",
        "",
    ]
    for p in result.preconditions:
        arg = "" if p.arg is None else f" = {p.arg}"
        lines.append(f"- `{p.name}{arg}`: **{'ok' if p.ok else 'FAILED'}** {p.details}")
    lines += [
        "",
        "## Readings",
        "",
        "| reading | own preconditions | status | precision (bits) | margin enclosure |",
        "|---|---|---|---|---|",
    ]
    for r in result.readings:
        m = r.margin.str(15, radius=True) if r.margin is not None else "-"
        if r.margin_exactly_zero:
            m = "0 (exact)"
        own = "; ".join(f"{p.name}={p.arg}: {'ok' if p.ok else 'FAILED'} {p.details}" for p in r.preconditions) or "-"
        lines.append(f"| {r.reading} | {own} | **{r.status.value}** | {r.precision or '-'} | `{m}` |")
    lines += [
        "",
        "COUNTEREXAMPLE means: all common and reading-specific preconditions verified exactly, and the whole Arb enclosure of "
        "`margin = RHS - LHS` lies below 0 (interval-arithmetic proof). Full data: the JSON file next to this.",
        "",
        f"Re-check: `python -m verify counterexamples/{c.id}/{g.digest()}.g6 --conjecture {c.id}`",
        "",
    ]
    return "\n".join(lines)


def write_counterexample(result: VerificationResult, outdir: Path) -> list[Path]:
    """Store a confirmed counterexample. Refuses anything that is not one."""
    if not result.is_counterexample or not result.preconditions_ok:
        raise ValueError("refusing to store a graph that is not a verified counterexample")
    assert all(
        result.reading(r).status is Status.COUNTEREXAMPLE for r in result.counterexample_readings
    )
    d = Path(outdir) / result.conjecture.id
    d.mkdir(parents=True, exist_ok=True)
    h = result.graph.digest()
    g6 = d / f"{h}.g6"
    js = d / f"{h}.verification.json"
    md = d / f"{h}.verification.md"
    g6.write_text(result.graph.to_graph6() + "\n")
    js.write_text(json.dumps(to_dict(result), indent=2, ensure_ascii=False) + "\n")
    md.write_text(to_markdown(result))
    return [g6, js, md]
