"""Verification driver: preconditions, then a precision ladder per reading.

Decision rule per reading (margin m, ``m < 0`` <=> violation):
  * all preconditions hold and the Arb enclosure of m lies entirely below 0
        -> COUNTEREXAMPLE (proved by interval arithmetic)
  * enclosure entirely >= 0, or m == 0 certified exactly          -> HOLDS
  * a precondition fails                                          -> PRECONDITION_FAILED
  * sign still open at the highest precision                      -> UNDECIDED (never a counterexample)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

from flint import arb

from conjectures._schema import Conjecture, variables
from verify import invariants, preconditions, spectral
from verify.evaluate import evaluate, exactly_zero
from verify.graph import Graph

PRECISIONS: tuple[int, ...] = (64, 256, 1024, 4096)


class Status(str, Enum):
    COUNTEREXAMPLE = "COUNTEREXAMPLE"
    HOLDS = "HOLDS"
    PRECONDITION_FAILED = "PRECONDITION_FAILED"
    UNDECIDED = "UNDECIDED"


@dataclass
class ReadingResult:
    reading: str
    inequality: str
    status: Status
    preconditions: list[preconditions.PreconditionResult] = field(default_factory=list)
    precision: int | None = None
    margin: arb | None = None
    margin_exactly_zero: bool = False
    values: dict[str, invariants.Value] = field(default_factory=dict)
    attempts: list[dict] = field(default_factory=list)


@dataclass
class VerificationResult:
    conjecture: Conjecture
    graph: Graph
    preconditions: list[preconditions.PreconditionResult]
    readings: list[ReadingResult]

    @property
    def preconditions_ok(self) -> bool:
        """Common preconditions only; reading-specific ones are in each ReadingResult."""
        return all(p.ok for p in self.preconditions)

    def reading(self, name: str) -> ReadingResult:
        for r in self.readings:
            if r.reading == name:
                return r
        raise KeyError(name)

    @property
    def counterexample_readings(self) -> list[str]:
        return [r.reading for r in self.readings if r.status is Status.COUNTEREXAMPLE]

    @property
    def is_counterexample(self) -> bool:
        return bool(self.counterexample_readings)


def verify(
    graph: Graph,
    conjecture: Conjecture,
    readings: list[str] | None = None,
    precisions: tuple[int, ...] = PRECISIONS,
) -> VerificationResult:
    unknown = conjecture.invariants - set(invariants.REGISTRY)
    if unknown:
        raise KeyError(f"conjecture {conjecture.id} uses unknown invariants {sorted(unknown)}")
    chosen = [conjecture.reading(n) for n in readings] if readings else list(conjecture.readings)

    pre = [preconditions.check(graph, p.name, p.arg) for p in conjecture.preconditions]
    if not all(p.ok for p in pre):
        return VerificationResult(
            conjecture,
            graph,
            pre,
            [
                ReadingResult(
                    r.name,
                    r.inequality.render(),
                    Status.PRECONDITION_FAILED,
                    [preconditions.check(graph, p.name, p.arg) for p in r.preconditions],
                )
                for r in chosen
            ],
        )

    ctx = invariants.Context(graph)
    results = []
    for reading in chosen:
        expr = reading.inequality.margin()
        own = [preconditions.check(graph, p.name, p.arg) for p in reading.preconditions]
        res = ReadingResult(reading.name, reading.inequality.render(), Status.UNDECIDED, own)
        if not all(p.ok for p in own):
            res.status = Status.PRECONDITION_FAILED
            results.append(res)
            continue
        for prec in precisions:
            try:
                values = {name: invariants.REGISTRY[name](ctx, prec) for name in sorted(variables(expr))}
            except spectral.PrecisionError as exc:
                res.attempts.append({"precision": prec, "outcome": f"precision insufficient: {exc}"})
                continue
            res.values, res.precision = values, prec
            if exactly_zero(expr, values):
                res.margin, res.margin_exactly_zero, res.status = arb(0), True, Status.HOLDS
                res.attempts.append({"precision": prec, "outcome": "margin == 0 certified exactly"})
                break
            margin = evaluate(expr, values, prec)
            res.margin = margin
            if margin < 0:
                res.status = Status.COUNTEREXAMPLE
            elif margin >= 0:
                res.status = Status.HOLDS
            res.attempts.append({"precision": prec, "margin": margin.str(20, radius=True)})
            if res.status is not Status.UNDECIDED:
                break
        results.append(res)
    return VerificationResult(conjecture, graph, pre, results)
