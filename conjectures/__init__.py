"""Published conjectures under test: main target, benchmark, and approved sweep candidates (Phase 5b)."""

from conjectures._schema import Conjecture
from conjectures.graffiti_129 import CONJECTURE as GRAFFITI_129
from conjectures.graffiti_143 import CONJECTURE as GRAFFITI_143
from conjectures.graffiti_197 import CONJECTURE as GRAFFITI_197
from conjectures.graffiti_698 import CONJECTURE as GRAFFITI_698
from conjectures.radenkovic_gutman_le_trees import CONJECTURE as RADENKOVIC_GUTMAN

REGISTRY: dict[str, Conjecture] = {
    c.id: c for c in (RADENKOVIC_GUTMAN, GRAFFITI_197, GRAFFITI_129, GRAFFITI_698, GRAFFITI_143)
}


def get(conjecture_id: str) -> Conjecture:
    try:
        return REGISTRY[conjecture_id]
    except KeyError:
        raise KeyError(f"unknown conjecture {conjecture_id!r}; known: {sorted(REGISTRY)}") from None
