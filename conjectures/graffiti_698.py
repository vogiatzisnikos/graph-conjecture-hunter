"""Sweep candidate: Graffiti 698, length of the vector of negative eigenvalues <= Randić index."""

from conjectures._graffiti_sources import ROUCAIROL_CAZENAVE, SURVEY, WOW_CONVENTIONS, WOW_URL
from conjectures._schema import Conjecture, Inequality, KnownGraph, Precondition, Reading, Source, Var

CONJECTURE = Conjecture(
    id="graffiti_698",
    title="Graffiti 698: Euclidean length of the negative adjacency eigenvalues <= Randić index",
    explanation=(
        "The square root of the sum of squares of the negative eigenvalues of a graph is at most its Randić "
        "index."
    ),
    readings=(
        Reading(
            "mult",
            "PRIMARY. Euclidean norm of the vector of negative adjacency eigenvalues, with multiplicity "
            "(survey: ||Lambda^-||, 'length' = Euclidean norm).",
            Inequality(Var("adjacency_negative_norm"), "<=", Var("randic")),
        ),
        Reading(
            "distinct",
            "Alternative: norm of the DISTINCT negative adjacency eigenvalues.",
            Inequality(Var("adjacency_negative_norm_distinct"), "<=", Var("randic")),
        ),
    ),
    preconditions=(Precondition("n_min", 1),),
    sources=(
        Source(
            citation="S. Fajtlowicz, Written on the Wall (Graffiti conjectures), version July 2004",
            url=WOW_URL,
            location="p. 104, no. 698",
            quote="698. lenght of negative eigenvalues <= the Randic Index.",
            checked="2026-12-20",
        ),
        WOW_CONVENTIONS,
        SURVEY,
        ROUCAIROL_CAZENAVE,
    ),
    status="sweep-candidate",
    interpretation_notes=(
        "Survey Table 6, p. 2318: '698  ||Lambda^-|| <= Ra  O'; 'length' = Euclidean norm (survey p. 2319).",
        "Graph class: all graphs (WoW p. 2). No. 698 is below 747, so connectivity is not implied.",
        "For graphs with a symmetric spectrum (e.g. bipartite), sum_{lambda<0} lambda^2 = m, so the "
        "conjecture reads sqrt(m) <= R there. Equality holds for every complete bipartite graph K_{a,b} "
        "(R = sqrt(ab) = sqrt(m)), in particular for stars and K2.",
    ),
    known_graphs=(
        KnownGraph("K2", "A_", {"mult": "HOLDS", "distinct": "HOLDS"}, "equality (exact)"),
        KnownGraph("S5", "Ds_", {"mult": "HOLDS", "distinct": "HOLDS"}, "star: equality R = 2 = sqrt(m) (exact)"),
        KnownGraph("K33", "EFz_", {"mult": "HOLDS", "distinct": "HOLDS"}, "complete bipartite: equality (exact)"),
        KnownGraph("C5", "Dhc", {"mult": "HOLDS", "distinct": "HOLDS"}),
        KnownGraph("K4", "C~", {"mult": "HOLDS", "distinct": "HOLDS"}),
        KnownGraph("Petersen", "IheA@GUAo", {"mult": "HOLDS", "distinct": "HOLDS"}, "norm 4, R = 5"),
    ),
)
