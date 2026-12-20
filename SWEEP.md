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

| Conjecture | Class | Result | Graphs at the largest n | Smallest margin of a non-equality case at the largest n (exact ball) | Run time at the largest n |
|---|---|---|---|---|---|
| 129 | all graphs | **no counterexample up to n = 10** | 12,005,168 | 0.0505 | 138 s |
| 698 | all graphs | **no counterexample up to n = 10** | 12,005,168 | 0.0646 | 138 s |
| 143 | connected graphs | **no counterexample up to n = 10** | 11,716,571 | 2.107 | 231 s |

Observations (exact, not claims about larger n):
- 129: equality holds exactly for K_k plus k − 2 isolated vertices (checked exactly for k ≤ 11). The family
  K_k minus a matching, plus isolated vertices, has a margin of about 1/k, which stays positive.
- 698: equality holds exactly for complete bipartite graphs (Ra = √(ab) = √m).
- 143: the margin stays above 1 for every n ≤ 10, far from a violation.

## Reading findings (alternative readings only, NOT counterexamples)

- 129, sample reading (1/(n−1)): violated already by K₂. Exactly verified violations: 5 at n = 10.
- 129, distinct-eigenvalue reading: violated already by the star K₁,₄. 27 float violations at n = 10; the 25 with the smallest float margin were checked exactly and all 25 are violations (the pipeline checks at most 25 per n for an alternative reading).
- 698 and 143, distinct readings: no exactly verified violation for n ≤ 10.
