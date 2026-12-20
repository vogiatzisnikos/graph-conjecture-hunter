# SWEEP.md: Phase 5b triage sweep over published Graffiti conjectures

Goal: find a genuine counterexample to a published conjecture. Candidates come from the Phase 5a triage (internal
list). Only a complete search (nauty `geng`) yields statements of the form "no counterexample up to n = N"; the
argument is in RIGOR.md, section 2. A find counts only after exact verification by `verify/` of **all**
preconditions under the **primary** reading. Violations that hold only under an alternative reading are listed
separately as *reading findings* and are **not** counterexamples.

Status wording: "no published refutation found as of <date>" refers to the search log below, not to a claim that
the conjecture is open.

## Status check before the search (2026-12-20)

Search log, run for each of Graffiti 20, 21, 129, 143 and 698:
- arXiv full-text search for "Graffiti" + the conjecture number, and for the statement in words;
- issues and code of the repository `the-omega-institute/trureturing` (search for the numbers and for
  "Graffiti"; hits only for unrelated issue numbers, and the "Cazenave Table 1" issues there refer to the
  machine-generated conjectures of Cazenave, arXiv:2611.03879, not to Graffiti);
- the papers citing Roucairol & Cazenave, arXiv:2409.18626 (Semantic Scholar, 24 citing papers, all titles and
  abstracts read; full texts of arXiv:2509.01607 and arXiv:2306.07956 searched);
- papers citing the survey of Aouchiche & Hansen (2010) that deal with energy, Randić index or Laplacian
  deviation.

| Conjecture | Statement (survey Table 6) | Result of the check | Decision |
|---|---|---|---|
| 20 | p⁺ ≤ Σ_{λᵢ>0} λᵢ | **Proved.** Pragada & Kumar, *Energy and independence number*, arXiv:2607.19817 (22 Jul 2026), prove E(G) ≥ 2(n − α) and derive E ≥ 2·max{n⁺, n⁻}, "which resolves [4, Conjectures #20, #21, Table 6]" ([4] = the survey). This covers the multiplicity reading and therefore also the distinct-eigenvalue reading. | struck |
| 21 | p⁻ ≤ Σ_{λᵢ>0} λᵢ | **Proved**, same paper. | struck |
| 129 | dev(Λ(L)) ≤ Ra | no published refutation found as of 2026-12-20 | searched |
| 143 | var(Λ⁺) ≤ m / l̄ | no published refutation found as of 2026-12-20 | searched |
| 698 | ‖Λ⁻‖ ≤ Ra | no published refutation found as of 2026-12-20 | searched |

Roucairol & Cazenave (arXiv:2409.18626, Table 1) list 129, 143 and 698 as open after their heuristic search; a
heuristic search is not a bound.

## Formalisation (checked against the page images of *Written on the Wall*, July 2004 version)

Verbatim:
- p. 65: "129. deviation of eigenvalues of Laplacian ≤ the Randic index."
- p. 66: "143. variance of positive eigenvalues ≤ size / average distance."
- p. 104: "698. lenght of negative eigenvalues ≤ the Randic Index."
- p. 1: "eigenvalues (unless it is explicitly stated) denote eigenvalues of the adjacency matrix of G."
- p. 2: "All conjectures are restricted to graphs in which all involved concepts are well defined, so for example
  conjectures involving distance are only for connected graphs."

Definitions (survey, p. 2319): the length of a vector is its Euclidean norm; var(Vec) = Σ(Vecᵢ − Mn(Vec))²/n;
dev = √var; Λ(M) is the vector of eigenvalues of M (with multiplicity); Λ⁺/Λ⁻ are its positive/negative components.

| Conjecture | Primary reading | Graph class | Alternative readings (reading findings only) |
|---|---|---|---|
| 129 | population deviation (1/n) of the Laplacian eigenvalues with multiplicity ≤ Randić index | all graphs, n ≥ 2 | sample deviation 1/(n−1); deviation of the distinct eigenvalues |
| 698 | Euclidean norm of the negative adjacency eigenvalues with multiplicity ≤ Randić index | all graphs | distinct negative eigenvalues |
| 143 | population variance of the positive adjacency eigenvalues with multiplicity ≤ m / l̄, l̄ = W / C(n,2) | connected graphs, n ≥ 2 | distinct positive eigenvalues |

Tests of the formalisation against statements in the same sources (`tests/test_sweep_formalisation.py`), each
checked exactly on all graphs with at most 7 vertices:
- survey Theorem 18(1), |λₙ| ≤ Ra (connected graphs): same Randić index and adjacency spectrum as 698; equality
  exactly for complete bipartite graphs;
- survey Theorem 6, λ₁ + l̄ ≤ n with equality iff Kₙ: fixes the normalisation of the average distance in 143;
- survey Table 6 no. 253 (status P), dev(Λ(L)) ≤ Δ*: same Laplacian deviation as 129;
- WoW 146 (survey: P), "The sum of positive eigenvalues ≤ size. The equality holds true iff the maximum degree
  is 1.": fixes size = m and the extraction of positive eigenvalues used in 143.

The sample reading of 129 fails already for K₂ (√2 > 1), and the distinct reading fails for the star K₁,₄
(√(14/3) > 2). Graffiti checked its conjectures against a database of graphs that contained such small graphs,
so both are unlikely to be the intended reading. This supports the choice of the primary reading.

## Results of the complete search (primary readings; details in `results/graffiti_<id>_complete.md`)

Every count matches OEIS (A000088 for all graphs, A001349 for connected graphs). Every graph with a float margin
below ε(n) was verified exactly.

| Conjecture | Class | Result | Graphs at the largest n | Smallest margin of a non-equality case at the largest n (exact ball) | Graph |
|---|---|---|---|---|---|
| 129 | all graphs | **no counterexample up to n = 11** | 1,018,997,864 | [0.012422413608184836 ± 7.9·10⁻¹⁹] | `J??CCEB_{F_` (K₆ + 5K₁) |
| 698 | all graphs | **no counterexample up to n = 11** | 1,018,997,864 | [0.06075100173564467 ± 5.1·10⁻¹⁸] | `J?B~vrw}Fw?` |
| 143 | connected graphs | **no counterexample up to n = 11** | 1,006,700,565 | [2.22887795020396547 ± 3.6·10⁻¹⁸] | `J??CE@_K?w?` |

Run for n = 11 (2026-12-20): one combined pass. geng generated all 1,018,997,864 graphs with 11 vertices once
(count = A000088(11)); each graph was parsed once and checked against all three conjectures, sharing the
eigenvalue computations. For 143 the connected graphs were selected by an exact BFS test, and their number
equals A001349(11) = 1,006,700,565. The combined pass took 6020 s with 11 processes; the exact checks of all
candidates took under one second in total. The combined search was tested to give exactly the same candidates and
smallest margins as the separate runs for n ≤ 9. n ≤ 10 come from separate runs per conjecture (n = 10: 138 s for
129 and 698, 231 s for 143).

Candidates at n = 11 (float margin < ε, all verified exactly): 129: one, the edgeless graph 11K₁ (both sides 0).
698: 31, all exact equality cases: the edgeless graph and every complete bipartite graph K_{a,b} plus
11 − a − b isolated vertices; 9 of them had a float margin slightly below 0, which is why the exact check is
needed. 143: none.

Observations (exact, not claims about larger n):
- 129: equality holds exactly for K_k plus k − 2 isolated vertices (checked exactly for k ≤ 11). The closest
  non-equality cases are nearby members of this family, e.g. K₆ + 5K₁ at n = 11 (one isolated vertex more than the
  equality case K₆ + 4K₁). The smallest non-equality margin is not monotone in n (0.0635, 0.0155, 0.0505, 0.0124
  for n = 8…11), because it depends on which members of the family fit into n vertices. The family K_k minus a
  matching, plus isolated vertices, has a margin of about 1/k, which stays positive.
- 698: equality holds exactly for complete bipartite graphs (Ra = √(ab) = √m). The smallest non-equality margin
  decreases slowly (0.0737, 0.0685, 0.0646, 0.0608 for n = 8…11).
- 143: the margin stays above 2 for n = 9…11, far from a violation.

## Reading findings (alternative readings only, NOT counterexamples)

- 129, sample reading (1/(n−1)): violated already by K₂. Exactly verified violations: 5 at n = 10, 5 at n = 11.
- 129, distinct-eigenvalue reading: violated already by the star K₁,₄. Float violations: 27 at n = 10, 48 at
  n = 11; at each n the 25 with the smallest float margin were checked exactly and all are violations (the
  pipeline checks at most 25 per n for an alternative reading).
- 698, distinct reading: no exactly verified violation for n ≤ 11. The exact checks returned UNDECIDED for 11, 15,
  16 and 16 candidates at n = 8, 9, 10 and 11: their float margin is 0 up to rounding, and the margin ball at
  4096 bits still contains 0. They are the same graphs as the equality cases of the primary reading (complete bipartite graphs plus isolated
  vertices); the exact equality certificate (Ra = √m for bipartite graphs, in surd canonical form) is implemented
  only for the primary reading. UNDECIDED is neither a violation nor a confirmation; this reading yields no claim either way.
- 143, distinct reading: no float candidate for n ≤ 11.
