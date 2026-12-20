"""Evaluation of the conjecture expression tree over certified Arb values.

Own tree walker (``search/`` has its own); the expression classes themselves are
plain data from ``conjectures/_schema.py``.
"""

from __future__ import annotations

from flint import arb, ctx, fmpq

from conjectures._schema import Add, Const, Expr, Mul, Neg, Sub, Var
from verify.invariants import Value


def evaluate(expr: Expr, values: dict[str, Value], prec: int) -> arb:
    with ctx.workprec(prec):
        return _eval(expr, values)


def _eval(expr: Expr, values: dict[str, Value]) -> arb:
    if isinstance(expr, Var):
        return values[expr.name].ball
    if isinstance(expr, Const):
        return arb(fmpq(expr.value.numerator, expr.value.denominator))
    if isinstance(expr, Neg):
        return -_eval(expr.x, values)
    if isinstance(expr, Add):
        return _eval(expr.a, values) + _eval(expr.b, values)
    if isinstance(expr, Sub):
        return _eval(expr.a, values) - _eval(expr.b, values)
    if isinstance(expr, Mul):
        return _eval(expr.a, values) * _eval(expr.b, values)
    raise TypeError(f"not an expression node: {expr!r}")


def exactly_zero(expr: Expr, values: dict[str, Value]) -> bool:
    """Certify ``expr == 0`` exactly, for the one pattern we can prove: ``Var a - Var b``
    where both invariants carry the same exact key: either an exact value (e.g. a canonical
    surd, see verify/surd.py) or the same exact data with the same function applied to it
    (e.g. the same Laplacian characteristic polynomial, hence the same spectral invariant).
    """
    if isinstance(expr, Sub) and isinstance(expr.a, Var) and isinstance(expr.b, Var):
        if expr.a.name == expr.b.name:
            return True
        ka, kb = values[expr.a.name].key, values[expr.b.name].key
        if ka is None or ka != kb:
            return False
        # ("exact_value", ...) keys denote the number itself; other keys only the data it depends on.
        return ka[0] == "exact_value" or _same_function(expr.a.name, expr.b.name)
    return False


# Invariant pairs that are the *same function* of the key they share.
_SAME_FUNCTION_OF_KEY = {frozenset({"laplacian_energy", "laplacian_energy_path"})}


def _same_function(a: str, b: str) -> bool:
    return a == b or frozenset({a, b}) in _SAME_FUNCTION_OF_KEY
