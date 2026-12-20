# graph-conjecture-hunter

[![DOI](https://zenodo.org/badge/github/1504232647.svg)](https://doi.org/10.5281/zenodo.25453414)

A counterexample search for published conjectures about graph invariants. Every claim it makes is backed either
by a complete enumeration or by an exact, independent verifier.

## Results

### Main target: Radenković–Gutman (trees, Laplacian energy)

Radenković & Gutman (J. Serb. Chem. Soc. 72 (2007) 1343–1350) conjectured that among all trees with n vertices
the path P_n has the smallest Laplacian energy LE(T) = Σ |μᵢ − 2m/n|. The published, completely checked range
is n ≤ 18 (Trevisan, Carvalho, Del Vecchio, Vinagre, Appl. Math. Lett. 24 (2011) 918–923).

**No counterexample among all trees with n ≤ 27 vertices.** This goes beyond the published range n ≤ 18; the
trees with 19…27 vertices number 1,198,533,052. The literature search behind this is logged in
[TARGETS.md](TARGETS.md).

- The enumeration is complete. `gentreeg` (nauty) generates every tree, and the count matches OEIS A000055 for
  every n.
- Every tree whose float margin lies below a rigorous error bound ε(n) was re-checked exactly. For each n this
  was P_n alone, whose margin is exactly 0.
- The smallest margin of any other tree stays near 0.3275. At n = 27 it is [0.327545205556192 ± 1.4·10⁻¹⁶].
  This is an observation, not evidence for larger n.

Per-n data: [results/radenkovic_gutman_complete.md](results/radenkovic_gutman_complete.md). The argument for
why the float filter cannot miss a counterexample is in [RIGOR.md](RIGOR.md), section 1.

### Graffiti sweep: conjectures 129, 698 and 143

These are three conjectures from Fajtlowicz's *Written on the Wall* for which no published refutation was found
as of 2026-12-20. Each formalisation was checked against examples and theorems from the sources before searching.

| Conjecture | Statement (primary reading) | Class | Result |
|---|---|---|---|
| 129 | deviation of the Laplacian eigenvalues ≤ Randić index | all graphs | no counterexample up to n = 11 |
| 698 | Euclidean norm of the negative adjacency eigenvalues ≤ Randić index | all graphs | no counterexample up to n = 11 |
| 143 | variance of the positive adjacency eigenvalues ≤ size / average distance | connected graphs | no counterexample up to n = 11 |

The statements are ambiguous (for example, eigenvalues with or without multiplicity). Only the primary reading
can yield a claim. Violations under alternative readings are reported separately as reading findings and are
not counterexamples. Details, verbatim sources and the status-check log are in [SWEEP.md](SWEEP.md), per-n data
in `results/graffiti_<id>_complete.md`, and the error analysis in [RIGOR.md](RIGOR.md), section 2.

Graffiti 197, which Roucairol & Cazenave refuted (arXiv 2409.18626), serves as a regression benchmark. Its
known counterexamples (C₁₆, C₁₇, C₂₁) are stored in `counterexamples/graffiti_197/` and re-verified by the tests.

## Architecture

1. **Search and verifier are separate.** `search/` is fast and uses float64 (numpy, batched `eigvalsh`).
   `verify/` is exact: integer characteristic polynomials (FLINT), certified root isolation in Arb ball
   arithmetic with a precision ladder up to 4096 bits, and exact surd arithmetic for equality cases. The two
   share no code, not even the graph6 parser. A result the verifier cannot decide is `UNDECIDED` and never counts
   as a counterexample.
2. **Rigorous ε.** Each float margin carries an a-priori error bound derived from the backward stability of the
   symmetric eigensolver, multiplied by a safety factor of 1000. Every graph with margin < ε(n) goes to the exact
   verifier, so the float filter cannot discard a true counterexample ([RIGOR.md](RIGOR.md)).
3. **Completeness by OEIS cross-check.** The number of generated graphs must match OEIS (A000055 for trees,
   A000088 for all graphs, A001349 for connected graphs) before a "no counterexample up to n" claim is written.

Each conjecture is one declarative file in `conjectures/` (invariants, inequality, preconditions, sources). The
margin is normalised as RHS − LHS, so margin < 0 means a violation.

## Reproduction

Requirements: Python 3.14 and nauty (`geng`, `gentreeg` on `PATH`). Python dependencies are pinned in
`requirements.txt`.

```sh
make setup                                    # create .venv, install pinned dependencies
make test                                     # regression tests
make verify                                   # re-verify every stored counterexample exactly
make search-trees N_MIN=4 N_MAX=20            # complete tree search (Radenković–Gutman)
make search-graphs N_MIN=2 N_MAX=9            # complete graph search, all three Graffiti conjectures in one pass
```

Larger n take long. On 12 cores n = 26 took about 33 minutes, n = 27 about 1.5 hours; the combined Graffiti pass over all 1,018,997,864 graphs with 11 vertices took
about 1.7 hours on 11 processes.

## Honesty rules

- Only a complete enumeration yields statements of the form "no counterexample up to n = N".
- Only published conjectures are used, and their status is taken from full texts, not abstracts or snippets.
- The project aims at refutation. It does not claim to prove any conjecture.

## How to cite

Please cite the archived software via its Zenodo concept DOI
[10.5281/zenodo.25453414](https://doi.org/10.5281/zenodo.25453414), which always resolves to the latest version.
Citation metadata is in [CITATION.cff](CITATION.cff); on GitHub, "Cite this repository" in the sidebar exports
it as BibTeX or APA.

## License

The code is licensed under the MIT License ([LICENSE](LICENSE)). The results and documentation (`results/`,
RIGOR.md, TARGETS.md, SWEEP.md) are licensed under CC BY 4.0 ([LICENSE-DATA](LICENSE-DATA)).
