"""Sweep candidate: Graffiti 143, variance of the positive eigenvalues <= size / average distance."""

from conjectures._graffiti_sources import ROUCAIROL_CAZENAVE, SURVEY, WOW_CONVENTIONS, WOW_URL
from conjectures._schema import Conjecture, Inequality, KnownGraph, Precondition, Reading, Source, Var

CONJECTURE = Conjecture(
    id="graffiti_143",
    title="Graffiti 143: variance of the positive adjacency eigenvalues <= size / average distance",
    explanation=(
        "In a connected graph, the variance of the positive eigenvalues is at most the number of edges divided "
        "by the average distance between two vertices."
    ),
    readings=(
        Reading(
            "mult",
            "PRIMARY. Population variance (1/k) of the k positive adjacency eigenvalues, with multiplicity; "
            "average distance over unordered pairs of distinct vertices.",
            Inequality(Var("adjacency_positive_variance"), "<=", Var("size_over_average_distance")),
        ),
        Reading(
            "distinct",
            "Alternative: variance of the DISTINCT positive adjacency eigenvalues.",
            Inequality(Var("adjacency_positive_variance_distinct"), "<=", Var("size_over_average_distance")),
        ),
    ),
    # average distance is a distance concept -> connected graphs only (WoW p. 2)
    preconditions=(Precondition("connected"), Precondition("n_min", 2)),
    sources=(
        Source(
            citation="S. Fajtlowicz, Written on the Wall (Graffiti conjectures), version July 2004",
            url=WOW_URL,
            location="p. 66, no. 143",
            quote="143. variance of positive eigenvalues <= size / average distance.",
            checked="2026-12-20",
        ),
        WOW_CONVENTIONS,
        SURVEY,
        ROUCAIROL_CAZENAVE,
    ),
    status="sweep-candidate",
    interpretation_notes=(
        "Survey Table 6, p. 2318: '143  var(Lambda^+) <= m / l-bar  O'.",
        "size = number of edges m; WoW 146 ('The sum of positive eigenvalues <= size. The equality holds "
        "true iff the maximum degree is 1.') only makes sense with size = m.",
        "Graph class: connected graphs, because average distance is a distance concept (WoW p. 2).",
        "Average distance l-bar = W / C(n, 2) (Wiener index over unordered pairs of distinct vertices), the "
        "standard definition; for K_n it gives l-bar = 1, matching the survey's Theorem 6 "
        "(lambda_1 + l-bar <= n, tight for K_n).",
    ),
    known_graphs=(
        KnownGraph("C5", "Dhc", {"mult": "HOLDS", "distinct": "HOLDS"}),
        KnownGraph("K4", "C~", {"mult": "HOLDS", "distinct": "HOLDS"}, "one positive eigenvalue: variance 0"),
        KnownGraph("Petersen", "IheA@GUAo", {"mult": "HOLDS", "distinct": "HOLDS"}, "var = 5/9, m/l-bar = 9"),
        KnownGraph("2K2", "C`", {"mult": "PRECONDITION_FAILED", "distinct": "PRECONDITION_FAILED"}, "disconnected"),
    ),
)
