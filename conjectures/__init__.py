"""Published conjectures under test: the main target and the benchmark (exactly two)."""

from conjectures._schema import Conjecture
from conjectures.graffiti_197 import CONJECTURE as GRAFFITI_197
from conjectures.radenkovic_gutman_le_trees import CONJECTURE as RADENKOVIC_GUTMAN

REGISTRY: dict[str, Conjecture] = {c.id: c for c in (RADENKOVIC_GUTMAN, GRAFFITI_197)}


def get(conjecture_id: str) -> Conjecture:
    try:
        return REGISTRY[conjecture_id]
    except KeyError:
        raise KeyError(f"unknown conjecture {conjecture_id!r}; known: {sorted(REGISTRY)}") from None
