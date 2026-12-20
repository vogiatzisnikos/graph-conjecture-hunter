"""Sweep candidate: Graffiti 129, deviation of the Laplacian eigenvalues <= Randić index."""

from conjectures._graffiti_sources import ROUCAIROL_CAZENAVE, SURVEY, WOW_CONVENTIONS, WOW_URL
from conjectures._schema import Conjecture, Inequality, KnownGraph, Precondition, Reading, Source, Var


def _reading(name: str, lhs: str, description: str, extra: tuple = ()) -> Reading:
    return Reading(name, description, Inequality(Var(lhs), "<=", Var("randic")), extra)


CONJECTURE = Conjecture(
    id="graffiti_129",
    title="Graffiti 129: deviation of the Laplacian eigenvalues <= Randić index",
    explanation=(
        "The standard deviation of the Laplacian eigenvalues of a graph is at most its Randić index, the sum "
        "over all edges of 1/sqrt(deg(u) deg(v))."
    ),
    readings=(
        _reading(
            "mult_pop",
            "laplacian_deviation",
            "PRIMARY. Population standard deviation (1/n) of the Laplacian eigenvalue vector, with multiplicity "
            "(survey definitions of dev and Lambda(L)).",
        ),
        _reading(
            "mult_sample",
            "laplacian_deviation_sample",
            "Alternative: sample standard deviation (1/(n-1)), with multiplicity.",
        ),
        _reading(
            "distinct_pop",
            "laplacian_deviation_distinct",
            "Alternative: population standard deviation of the DISTINCT Laplacian eigenvalues.",
        ),
    ),
    # All involved concepts are defined for every graph (WoW p. 2), so no connectivity requirement.
    preconditions=(Precondition("n_min", 2),),
    sources=(
        Source(
            citation="S. Fajtlowicz, Written on the Wall (Graffiti conjectures), version July 2004",
            url=WOW_URL,
            location="p. 65, no. 129",
            quote="129. deviation of eigenvalues of Laplacian <= the Randic index.",
            checked="2026-12-20",
        ),
        WOW_CONVENTIONS,
        SURVEY,
        ROUCAIROL_CAZENAVE,
    ),
    status="sweep-candidate",
    interpretation_notes=(
        "Survey Table 6, p. 2318: '129  dev(Lambda(L)) <= Ra  O'.",
        "Graph class: all graphs. WoW p. 2 restricts conjectures only to graphs where all concepts are "
        "defined; Laplacian eigenvalues and the Randić index (a sum over edges) are defined for every graph.",
        "dev uses 1/n (survey p. 2319). With multiplicity, var = (M1 + 2m)/n - (2m/n)^2 exactly (traces of "
        "L and L^2), so the primary reading is a purely degree-based inequality.",
        "Equality holds for K2 (both sides 1). For stars K_{1,n-1}, var/R^2 = 1 - (2n-4)/n^2, so the "
        "inequality is asymptotically tight on stars.",
        "The sample reading (1/(n-1)) already fails for K2 (sqrt(2) > 1), which Graffiti's own database "
        "would have contained; this supports the population reading as the intended one.",
    ),
    known_graphs=(
        KnownGraph("K2", "A_", {"mult_pop": "HOLDS", "mult_sample": "COUNTEREXAMPLE", "distinct_pop": "HOLDS"},
                   "equality in the primary reading (exact)"),
        KnownGraph("S5", "Ds_", {"mult_pop": "HOLDS", "mult_sample": "HOLDS", "distinct_pop": "COUNTEREXAMPLE"},
                   "star K_{1,4}: R = 2, dev = sqrt(3.04); distinct Laplacian eigenvalues {0,1,5} give sqrt(14/3) > 2"),
        KnownGraph("C5", "Dhc", {"mult_pop": "HOLDS", "mult_sample": "HOLDS", "distinct_pop": "HOLDS"}),
        KnownGraph("K4", "C~", {"mult_pop": "HOLDS", "mult_sample": "HOLDS", "distinct_pop": "HOLDS"}),
        KnownGraph("E3", "B?", {"mult_pop": "HOLDS", "mult_sample": "HOLDS", "distinct_pop": "HOLDS"},
                   "edgeless: both sides exactly 0"),
    ),
)
