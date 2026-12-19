# RIGOR.md: Why "no counterexample up to n = N" is reliable for the main target

Applies to the complete search for the Radenković–Gutman conjecture: LE(P_n) ≤ LE(T) for all trees T with n vertices.
The search itself is in `search/complete_trees.py`, the orchestration in `pipeline/complete_trees.py`, the results
are in `results/`.

We write "no counterexample among all trees with n vertices" only if **all three** conditions hold:

1. **Completeness.** `gentreeg` (nauty) generates every tree with n vertices exactly once up to isomorphism. We
   count the generated trees and compare with OEIS A000055(n). If the number differs, no statement is made. In
   parallel runs over `res/mod`, the counts of the parts are added. A test checks that the parts are disjoint and
   together cover everything.
2. **Float filter with a proven error bound.** For every tree we compute
   `m̂(T) = LÊ(T) − LÊ(P_n)` in float64 (batched `numpy.linalg.eigvalsh`, LAPACK). Every tree with
   `m̂(T) < ε(n)` goes to the exact check (3). The same holds for every tree with a non-finite value. If
   `|m̂(T) − m(T)| < ε(n)` for all T, then every tree with true margin m(T) < 0 is guaranteed to reach (3).
3. **Exact check.** `verify/` computes the characteristic polynomial over ℤ and isolates the roots with Arb. A
   candidate counts as "holds" only if the Arb interval of the margin lies entirely ≥ 0 or the margin is exactly 0.
   Exactly 0 means: the same Laplacian polynomial as P_n, i.e. T ≅ P_n. An `UNDECIDED` or `COUNTEREXAMPLE` voids the
   statement for that n.

## Error bound ε(n)

u = 2⁻⁵³ is the unit roundoff of IEEE double. The bound is computed in `search/complete_trees.py`
(`le_error_bound`, `epsilon`).

**Eigenvalues.** The Laplacian matrix L has integer entries of absolute value ≤ n and is exactly representable in
float64. LAPACK's symmetric eigensolver is backward stable. The computed eigenvalues μ̂_i are therefore the exact
eigenvalues of L + E with ‖E‖₂ ≤ p(n)·u·‖L‖₂ (LAPACK Users' Guide, 3rd ed., sect. 4.7; Golub & Van Loan,
sect. 8.3/8.4). By Weyl, `|μ̂_i − μ_i| ≤ ‖E‖₂` for the sorted eigenvalues. We use:

- **‖L‖₂ ≤ 2Δ ≤ 2(n−1).** The Gershgorin discs are [d_v − d_v, d_v + d_v].
- **p(n) := n².** LAPACK describes p(n) only as a "modestly growing function"; in its own error bounds it
  effectively uses p(n) ≈ 1. n² is deliberately pessimistic.

Hence `δ_eig = n² · u · 2(n−1)` per eigenvalue.

**Laplacian energy.** `LE = Σ_i |μ_i − d̄|` with d̄ = 2(n−1)/n.
- d̄ is rounded once: error ≤ 2u.
- |·| is 1-Lipschitz, so each summand moves by at most `δ_eig + 2u` due to eigenvalue and d̄ errors.
- Subtraction and absolute value: summand ≤ 2n, relative error ≤ u, so ≤ 2n·u.
- Recursive summation of n non-negative terms, each ≤ 2n: error ≤ n·u·Σ ≤ 2n³·u.

In total:

    B(n) = n · (δ_eig + 2u + 2n·u) + 2n³·u          (le_error_bound)

LÊ(P_n) is computed from the closed form μ_k = 2 − 2cos(πk/n). Its error (a few ulp per term) is much smaller than
B(n), so we use B(n) for the path as well. The final subtraction has |m| ≤ 4n², hence an error ≤ 4n²·u. Therefore:

    |m̂ − m| ≤ 2·B(n) + 4n²·u,        ε(n) := S · (2·B(n) + 4n²·u)   with safety factor S = 1000.

| n | ε(n) |
|---|---|
| 12 | 9.3e-9 |
| 18 | 4.7e-8 |
| 24 | 1.5e-7 |

**Empirical cross-check.**
- In every run, all exactly verified trees are compared: the candidates plus the 5 smallest non-paths per n. For
  each, the distance |float − Arb midpoint| is logged (`max float err / ε` in
  `results/radenkovic_gutman_complete.md`). So far this value is about 10⁻⁶·ε or below.
- The test `test_float_error_within_bound_without_safety_factor` checks on random trees with n up to 45 that the
  error is below B(n) even **without** the safety factor.

## Assumptions (stated honestly)

- **LAPACK error model.** The backward stability of `eigvalsh` (OpenBLAS/LAPACK from the numpy wheel) is a standard
  result of numerical linear algebra, but the concrete implementation is not formally verified. Safeguards: the
  pessimistic p(n) = n², the factor S = 1000 and the empirical cross-check. Anyone who trusts no floating-point
  assumption at all would have to check all trees exactly. That costs about 10 ms per tree versus about 20 µs, i.e.
  roughly 500 times more.
- **Correctness of gentreeg.** Safeguarded by the comparison with A000055. A matching count does not rule out
  duplicates combined with missing trees. In the tests we additionally check for n ≤ 13 that the generated trees are
  pairwise non-isomorphic.
- **Exact verifier.** FLINT/Arb (python-flint 0.9.0, FLINT 3.6.0) is assumed to be correct.

## Distance to the bound (for context, not part of the argument)

The smallest margin of a non-path lies between about 0.17 and 0.33 for n ≤ 12, i.e. many orders of magnitude larger
than ε(n). In practice, therefore, only P_n itself falls below ε for each n, with margin exactly 0.
