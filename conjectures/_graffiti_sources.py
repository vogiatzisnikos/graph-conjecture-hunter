"""Sources shared by the Graffiti sweep candidates (full texts read on 2026-12-20)."""

from conjectures._schema import Source

WOW_URL = "https://github.com/RoucairolMilo/refutation-COCOON2022/blob/main/wow-july2004.pdf"

WOW_CONVENTIONS = Source(
    citation="S. Fajtlowicz, Written on the Wall (Graffiti conjectures), version July 2004",
    url=WOW_URL,
    location="pp. 1-2 (general conventions)",
    quote=(
        "G always denotes a graph, n the number of its vertices and eigenvalues (unless it is explicitly "
        "stated) denote eigenvalues of the adjacency matrix of G. | All conjectures are restricted to graphs "
        "in which all involved concepts are well defined, so for example conjectures involving distance are "
        "only for connected graphs."
    ),
    checked="2026-12-20",
)

SURVEY = Source(
    citation=(
        "M. Aouchiche, P. Hansen, A survey of automated conjectures in spectral graph theory, "
        "Linear Algebra Appl. 432 (2010) 2293-2322"
    ),
    url="https://doi.org/10.1016/j.laa.2009.06.015",
    location="Table 6, p. 2318 (status O = open); notation pp. 2312 and 2319",
    quote=(
        "The length ||Vec|| of a vector Vec is its euclidian norm [...] The variance var(Vec) of a vector Vec "
        "is defined by var(Vec) = sum_{i=1}^n (Vec_i - Mn(Vec))^2 / n. The standard deviation is defined by "
        "dev(Vec) = sqrt(var(Vec)). [...] Lambda(M) [denotes] the vector of eigenvalues of M"
    ),
    checked="2026-12-20",
)

ROUCAIROL_CAZENAVE = Source(
    citation=(
        "M. Roucairol, T. Cazenave, Refutation of Spectral Graph Theory Conjectures with Search Algorithms, "
        "arXiv:2409.18626v1 (2024); ECAI 2025 version, Table 1"
    ),
    url="https://arxiv.org/abs/2409.18626",
    location="Table 1 (status O, heuristic search up to the listed size, no counterexample)",
    quote="O means the conjecture is open to be proved or refuted.",
    checked="2026-12-20",
)
