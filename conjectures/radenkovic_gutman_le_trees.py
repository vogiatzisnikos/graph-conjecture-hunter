"""Main target: Radenković–Gutman, the path minimises Laplacian energy among trees.

Status: target. As of 2026-12-19 no published counterexample was found
(search log in TARGETS.md).
"""

from conjectures._schema import (
    Conjecture,
    Inequality,
    KnownGraph,
    Precondition,
    Reading,
    Source,
    Var,
)

CONJECTURE = Conjecture(
    id="radenkovic_gutman_le_trees",
    title="Radenković–Gutman: P_n has the smallest Laplacian energy among n-vertex trees",
    explanation=(
        "Among all trees with the same number of vertices, the path has the smallest Laplacian energy, "
        "i.e. the smallest total deviation of the Laplacian eigenvalues from their mean."
    ),
    readings=(
        Reading(
            name="standard",
            description=(
                "LE(G) = sum_i |mu_i - 2m/n| over the Laplacian eigenvalues mu_i (with multiplicity); "
                "claim LE(P_n) <= LE(T). margin = LE(T) - LE(P_n)."
            ),
            inequality=Inequality(
                lhs=Var("laplacian_energy_path"),
                relation="<=",
                rhs=Var("laplacian_energy"),
            ),
        ),
    ),
    preconditions=(
        Precondition("tree"),
        Precondition("n_min", 4),
    ),
    sources=(
        Source(
            citation=(
                "S. Radenković, I. Gutman, Total π-electron energy and Laplacian energy: How far the analogy "
                "goes?, J. Serb. Chem. Soc. 72 (12) (2007) 1343–1350"
            ),
            url="https://doi.org/10.2298/JSC0712343R",
            location="p. 1344 eq. (2) (definition of LE); p. 1348 'Rule 2'; p. 1347 (computer search n <= 17)",
            quote=(
                "Rule 2. Among the n-vertex trees, the path Pn has the smallest Laplacian energy. [...] "
                "Rule 2 holds for all n >= 4, and in a trivial manner also for n = 1,2,3."
            ),
            checked="2026-12-19",
        ),
        Source(
            citation=(
                "H. A. Ganie, B. A. Rather, S. Pirzada, On a conjecture of Laplacian energy of trees, "
                "arXiv:2107.09162 (DMAA 14 (2022) 2250009)"
            ),
            url="https://arxiv.org/abs/2107.09162",
            location="Introduction, Conjecture 1",
            quote="Let T be a tree on n vertices. Then LE(P_n) <= LE(T) <= LE(S_n).",
            checked="2026-12-19",
        ),
    ),
    status="target",
    interpretation_notes=(
        "Eq. (4) of the primary source is printed as LE(Pn) > LE(Tn) > LE(Sn), contradicting Rules 1 and 2 "
        "of the same paper; Rule 2 is authoritative and matches the follow-up literature.",
        "T isomorphic to P_n gives margin exactly 0 (not a violation of '<=').",
        "Complete search reported in the literature: all trees with n <= 18 (Trevisan, Carvalho, Del Vecchio, "
        "Vinagre, Appl. Math. Lett. 24 (2011) 918-923, p. 919 and proof of Thm. 4; full text read 2026-12-19). "
        "Primary source: n <= 17.",
    ),
    known_graphs=(
        KnownGraph("P8", "GhCGGC", {"standard": "HOLDS"}, "path itself: exact equality, margin = 0"),
        KnownGraph("S8", "GsaCC?", {"standard": "HOLDS"}, "star: maximal LE among trees (Fritscher et al.)"),
        KnownGraph("spider8", "GhC_GC", {"standard": "HOLDS"}, "small branched tree"),
        KnownGraph("C5", "Dhc", {"standard": "PRECONDITION_FAILED"}, "not a tree"),
        KnownGraph("P3", "Bg", {"standard": "PRECONDITION_FAILED"}, "n < 4"),
    ),
)
