"""Declarative schema for conjecture files.

A conjecture file states *what* is claimed, never *how* it is computed:
invariants are referenced by name, and both registries (``search/`` in float64,
``verify/`` exactly) evaluate the same small expression tree independently.

The expression language is deliberately tiny (variables, rational constants,
+, -, unary minus, *) and is a plain data structure, so no string is ever
``eval``-ed.

Margin convention (project-wide): ``margin(G) = RHS - LHS`` normalised so that
``margin < 0`` <=> the inequality is violated.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction
from typing import Union

# --------------------------------------------------------------------------- #
# Expression tree
# --------------------------------------------------------------------------- #


@dataclass(frozen=True)
class Var:
    """Reference to a named invariant of the graph under test."""

    name: str


@dataclass(frozen=True)
class Const:
    """Exact rational constant."""

    value: Fraction

    def __post_init__(self) -> None:
        object.__setattr__(self, "value", Fraction(self.value))


@dataclass(frozen=True)
class Neg:
    x: "Expr"


@dataclass(frozen=True)
class Add:
    a: "Expr"
    b: "Expr"


@dataclass(frozen=True)
class Sub:
    a: "Expr"
    b: "Expr"


@dataclass(frozen=True)
class Mul:
    a: "Expr"
    b: "Expr"


Expr = Union[Var, Const, Neg, Add, Sub, Mul]


def variables(expr: Expr) -> frozenset[str]:
    """All invariant names an expression depends on."""
    if isinstance(expr, Var):
        return frozenset({expr.name})
    if isinstance(expr, Const):
        return frozenset()
    if isinstance(expr, Neg):
        return variables(expr.x)
    if isinstance(expr, (Add, Sub, Mul)):
        return variables(expr.a) | variables(expr.b)
    raise TypeError(f"not an expression node: {expr!r}")


def render(expr: Expr) -> str:
    """Human-readable rendering (for reports only)."""
    if isinstance(expr, Var):
        return expr.name
    if isinstance(expr, Const):
        return str(expr.value)
    if isinstance(expr, Neg):
        return f"-({render(expr.x)})"
    if isinstance(expr, Add):
        return f"({render(expr.a)} + {render(expr.b)})"
    if isinstance(expr, Sub):
        return f"({render(expr.a)} - {render(expr.b)})"
    if isinstance(expr, Mul):
        return f"({render(expr.a)} * {render(expr.b)})"
    raise TypeError(f"not an expression node: {expr!r}")


# --------------------------------------------------------------------------- #
# Conjecture structure
# --------------------------------------------------------------------------- #

RELATIONS = ("<=", ">=")


@dataclass(frozen=True)
class Inequality:
    """``lhs relation rhs``. Only non-strict relations are supported.

    Strict relations would make exact equality a counterexample, which interval
    arithmetic cannot certify; they are rejected until an exact equality test
    exists.
    """

    lhs: Expr
    relation: str
    rhs: Expr

    def __post_init__(self) -> None:
        if self.relation not in RELATIONS:
            raise ValueError(f"unsupported relation {self.relation!r}; use one of {RELATIONS}")

    def margin(self) -> Expr:
        """Expression whose value is < 0 exactly when the inequality fails."""
        if self.relation == "<=":
            return Sub(self.rhs, self.lhs)
        return Sub(self.lhs, self.rhs)

    def render(self) -> str:
        return f"{render(self.lhs)} {self.relation} {render(self.rhs)}"


@dataclass(frozen=True)
class Reading:
    """One formalisation of the conjecture.

    Some published statements are ambiguous (e.g. "2-nd smallest eigenvalue"
    with or without multiplicity). Each reading is verified separately; the
    first reading of a conjecture is its primary one. A reading may add its own
    preconditions (e.g. a convention that changes a hypothesis).
    """

    name: str
    description: str
    inequality: Inequality
    preconditions: tuple["Precondition", ...] = ()


@dataclass(frozen=True)
class Precondition:
    """Named precondition, checked exactly by each registry.

    Known names: ``connected``, ``tree``, ``n_min`` (arg: int),
    ``odd_le_even_distance_sum`` (arg: 1 = v itself counts as at even distance 0
    from v, 0 = it does not).
    """

    name: str
    arg: int | None = None

    def render(self) -> str:
        return self.name if self.arg is None else f"{self.name}={self.arg}"


@dataclass(frozen=True)
class Source:
    citation: str
    url: str
    location: str
    quote: str
    checked: str  # ISO date the full text was read


@dataclass(frozen=True)
class KnownGraph:
    """A graph with a documented expected outcome (used by regression tests)."""

    label: str
    graph6: str
    expected: dict[str, str]  # reading name -> expected status
    note: str = ""


@dataclass(frozen=True)
class Conjecture:
    id: str
    title: str
    explanation: str
    readings: tuple[Reading, ...]
    preconditions: tuple[Precondition, ...]
    sources: tuple[Source, ...]
    status: str  # "target" | "benchmark-refuted" | "sweep-candidate"
    interpretation_notes: tuple[str, ...] = ()
    known_graphs: tuple[KnownGraph, ...] = field(default=())

    def __post_init__(self) -> None:
        if self.status not in ("target", "benchmark-refuted", "sweep-candidate"):
            raise ValueError(f"unknown status {self.status!r}")
        if not self.readings:
            raise ValueError("a conjecture needs at least one reading")
        names = [r.name for r in self.readings]
        if len(set(names)) != len(names):
            raise ValueError("reading names must be unique")

    @property
    def primary(self) -> Reading:
        return self.readings[0]

    def reading(self, name: str) -> Reading:
        for r in self.readings:
            if r.name == name:
                return r
        raise KeyError(f"{self.id} has no reading {name!r}; known: {[r.name for r in self.readings]}")

    @property
    def invariants(self) -> frozenset[str]:
        out: frozenset[str] = frozenset()
        for r in self.readings:
            out |= variables(r.inequality.lhs) | variables(r.inequality.rhs)
        return out
