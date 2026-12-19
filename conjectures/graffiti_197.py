"""Benchmark: Graffiti 197 (already refuted by Roucairol & Cazenave, 2024).

The statement in arXiv 2409.18626 drops both the leading minus sign and the
section hypothesis of "Written on the Wall"; this file follows the original
(see TARGETS.md, section 3).
"""

from conjectures._schema import (
    Conjecture,
    Inequality,
    KnownGraph,
    Neg,
    Precondition,
    Reading,
    Source,
    Var,
)

CONJECTURE = Conjecture(
    id="graffiti_197",
    title="Graffiti 197: -(2nd smallest adjacency eigenvalue) <= range of the gravity-matrix eigenvalues",
    explanation=(
        "In a connected graph where odd-distance vertex pairs do not outnumber even-distance pairs, minus the "
        "second smallest eigenvalue is at most the spread (max - min) of the eigenvalues of the gravity matrix."
    ),
    readings=tuple(
        Reading(
            name=f"{lam}_{conv}",
            description=(
                {
                    "mult": "2nd smallest adjacency eigenvalue counted WITH multiplicity (lambda_{n-1}).",
                    "distinct": "2nd smallest DISTINCT adjacency eigenvalue.",
                }[lam]
                + " "
                + {
                    "excl": "E(v) excludes v itself (convention of Roucairol & Cazenave's code).",
                    "incl": "E(v) includes v itself (distance 0 is even).",
                }[conv]
            ),
            inequality=Inequality(
                lhs=Neg(Var(f"adjacency_second_smallest_{lam}")), relation="<=", rhs=Var("gravity_eigen_range")
            ),
            preconditions=(Precondition("odd_le_even_distance_sum", 1 if conv == "incl" else 0),),
        )
        # primary reading first: the one that reproduces the published refutation
        for lam, conv in (("mult", "excl"), ("distinct", "excl"), ("mult", "incl"), ("distinct", "incl"))
    ),
    preconditions=(
        Precondition("connected"),
        Precondition("n_min", 2),
    ),
    sources=(
        Source(
            citation="S. Fajtlowicz, Written on the Wall (Graffiti conjectures), version July 2004",
            url="https://github.com/RoucairolMilo/refutation-COCOON2022/blob/main/wow-july2004.pdf",
            location=(
                "p. 71 (no. 197); p. 69 section header 181:204; p. 44 (no. 96, vectors E and D); "
                "p. 52 (gravity matrix)"
            ),
            quote=(
                "197. - 2-nd smallest eigenvalue <= range of eigenvalues of the gravity matrix. | "
                "Conjectures for connected graphs in which the sum of components of D is <= the sum of "
                "components of E (181:204)"
            ),
            checked="2026-12-19",
        ),
        Source(
            citation=(
                "M. Roucairol, T. Cazenave, Refutation of Spectral Graph Theory Conjectures with Search "
                "Algorithms, arXiv:2409.18626v1 (2024); ECAI 2025 version"
            ),
            url="https://arxiv.org/abs/2409.18626",
            location="Section 5.1, Figure 7; Section 5.2 (erratum on 'range' and 'gravity')",
            quote="our algorithms find a counterexample with the cycle of length 17",
            checked="2026-12-19",
        ),
        Source(
            citation=(
                "M. Aouchiche, P. Hansen, A survey of automated conjectures in spectral graph theory, "
                "Linear Algebra Appl. 432 (2010) 2293-2322"
            ),
            url="https://doi.org/10.1016/j.laa.2009.06.015",
            location="Table 6, p. 2318 (section 'If sum Od(v) <= sum Ev(v)'); notation p. 2312; gravity p. 2319",
            quote="197  -lambda_{n-1} <= Rg(Lambda(Gr))  O",
            checked="2026-12-19",
        ),
    ),
    status="benchmark-refuted",
    interpretation_notes=(
        "'eigenvalue' without qualifier = adjacency matrix (WoW convention, cf. p. 52).",
        "The leading '-' is a minus sign (same pattern as WoW 199, 207); without it C17 does not violate "
        "the inequality with the paper's own numbers.",
        "The Aouchiche-Hansen survey (Table 6) confirms the minus sign and the section hypothesis "
        "sum Od <= sum Ev.",
        "range = max - min ('usual' range, as in Roucairol & Cazenave; 'scope' Sp in the survey's notation). "
        "The survey formalises 197 with Rg = number of distinct values; that reading is NOT used here and "
        "C17/C21 are not counterexamples under it.",
        "The survey's gravity matrix (d(u) d(v) d(u,v), no 1/(n-1)) differs from WoW p. 52; WoW is followed.",
        "E(v) / D(v) = number of vertices at even / odd distance from v (WoW no. 96). Whether v itself "
        "(distance 0) is in E(v) is not specified; both conventions are separate readings. Roucairol & "
        "Cazenave's code (refutationGBR, invariants.rs, even_vec) excludes v. Inclusion is supported by "
        "WoW 322 (Inverse Even = sum 1/Ev(v)), which would divide by zero for K2 otherwise.",
        "With E(v) including v, every even cycle has sum D = sum E, and C16 (n = 16) violates both "
        "eigenvalue readings; under the exclusive convention C16 fails the hypothesis and C17 is the "
        "smallest cycle counterexample, as published.",
        "Gravity matrix (WoW p. 52): entry 0 if u = v or no u-v path, else (1/(n-1)) deg(u) deg(v) / d(u,v).",
    ),
    known_graphs=(
        KnownGraph(
            "C17",
            "PhCGGC@?G?_@?@??_?G?@_?C",
            {"mult_excl": "COUNTEREXAMPLE", "distinct_excl": "HOLDS", "mult_incl": "COUNTEREXAMPLE", "distinct_incl": "HOLDS"},
            "Roucairol & Cazenave's counterexample; violates only the multiplicity readings",
        ),
        KnownGraph(
            "C21",
            "ThCGGC@?G?_@?@??_?G?@??C??G??G??E??@",
            {"mult_excl": "COUNTEREXAMPLE", "distinct_excl": "COUNTEREXAMPLE", "mult_incl": "COUNTEREXAMPLE", "distinct_incl": "COUNTEREXAMPLE"},
            "violates all four readings",
        ),
        KnownGraph(
            "C16",
            "OhCGGC@?G?_@?@??_?K?@",
            {"mult_excl": "PRECONDITION_FAILED", "distinct_excl": "PRECONDITION_FAILED", "mult_incl": "COUNTEREXAMPLE", "distinct_incl": "COUNTEREXAMPLE"},
            "inclusive convention only: sum D = sum E = 128; exclusive: sum E = 112 < 128",
        ),
        KnownGraph(
            "C13",
            "LhCGGC@?G?_@_@",
            {"mult_excl": "HOLDS", "distinct_excl": "HOLDS", "mult_incl": "HOLDS", "distinct_incl": "HOLDS"},
            "smaller 4k+1 cycle, positive margin",
        ),
        KnownGraph(
            "C15",
            "NhCGGC@?G?_@?@??o?G",
            {"mult_excl": "PRECONDITION_FAILED", "distinct_excl": "PRECONDITION_FAILED", "mult_incl": "PRECONDITION_FAILED", "distinct_incl": "PRECONDITION_FAILED"},
            "raw margin < 0 but sum D > sum E in both conventions: not a valid counterexample",
        ),
        KnownGraph(
            "C17+C3",
            "ShCGGC@?G?_@?@??_?G?@_?C?????G??K",
            {"mult_excl": "PRECONDITION_FAILED", "distinct_excl": "PRECONDITION_FAILED", "mult_incl": "PRECONDITION_FAILED", "distinct_incl": "PRECONDITION_FAILED"},
            "disconnected",
        ),
    ),
)
