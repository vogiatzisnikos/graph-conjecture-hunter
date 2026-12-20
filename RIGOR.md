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

---

# Section 2: Complete graph search for the Graffiti sweep candidates (129, 698, 143)

Search: `search/complete_graphs.py`; orchestration: `pipeline/complete_graphs.py`; results:
`results/graffiti_<id>_complete.{jsonl,md}`. The argument has the same three parts as above.

1. **Completeness.** `geng n` (all graphs: 129, 698) or `geng -c n` (connected graphs: 143) is run in
   `res/mod` shards; the total count is compared with OEIS A000088(n) or A001349(n). A test checks for n = 7 that the
   shards partition the class and give the same candidates as an unsharded run. The batched graph6 decoder is
   tested against networkx.
2. **Float filter with a proven error bound**, for the **primary reading only**. The margin
   `m̂ = RHS − LHS` is computed in float64 for every graph; every graph with `m̂ < ε(n)` or a non-finite value
   goes to `verify/`. ε(n) = S · (E_LHS(n) + E_RHS(n) + u·(|LHS|_max + |RHS|_max)) with S = 1000.
3. **Exact check** by `verify/` (characteristic polynomials over ℤ, Arb root isolation, exact surd arithmetic for
   the Randić index). Equality cases are certified exactly: both sides are reduced to the canonical form
   Σ a_s √s (s squarefree, a_s rational), so e.g. K2, stars and complete bipartite graphs give the margin
   **exactly 0** and are recorded as "holds (equality)", not as undecided.

Alternative readings (sample deviation, distinct eigenvalues) are evaluated too, but they never yield a statement
"no counterexample". For the distinct readings, equal eigenvalues are grouped with a float tolerance, so no error
bound is claimed. Their exactly verified violations are reported as *reading findings* in SWEEP.md.

## Error bounds per invariant

δ(n) = n²·u·(n − 1) bounds the eigenvalue error of the adjacency matrix (‖A‖₂ ≤ n − 1, same backward-stability
argument and pessimistic p(n) = n² as in section 1).

| invariant | computation | bound E(n) | argument |
|---|---|---|---|
| Randić index R | Σ over edges of 1/√(d_u d_v) | m·4u + n³u | every term in (0, 1], few roundings each; summation of ≤ n² terms with Σ ≤ n |
| dev(Λ(L)), population (129 primary) | √I / n with the **exact integer** I = n(M1 + 2m) − 4m² | 4nu | var = tr(L²)/n − (tr L/n)² and tr L = 2m, tr L² = M1 + 2m. No eigenvalues are computed, so only sqrt and division round |
| ‖Λ⁻(A)‖ (698 primary) | √(Σ_{λ<0} λ²) | max(2n(n−1)δ + nδ² + 4n³u, √n·δ) + nu | x ↦ x²·[x<0] is 2(n−1)-Lipschitz on [−(n−1), n−1]. If there is an edge, then λ_min ≤ −1, so s = Σλ² ≥ 1 and the square root does not amplify the error. An edgeless graph has all λ̂ within δ of 0 |
| var(Λ⁺(A)) (143 primary) | population variance of the eigenvalues > τ | 2(n−1)δ + 2δ² + 8n(n−1)²u | needs an **exact** classification of zero eigenvalues (below); after that, var(λ+e) = var(λ) + 2cov(λ, e) + var(e) with \|cov\| ≤ (n−1)δ and var(e) ≤ δ² |
| m / l̄ (143) | m·n(n−1)/(2W), W = Wiener index (exact integer by batched BFS) | 2n²u | 3 roundings, value ≤ n²/2 |

**Exact zero classification (143).** The nonzero eigenvalues of A are the roots of q(x) = p(x)/x^k, whose constant
term is a nonzero integer, so their product has absolute value ≥ 1. Since every |λ| ≤ n − 1, every nonzero
eigenvalue satisfies |λ| ≥ (n − 1)^−(n−1). With τ = ½ (n − 1)^−(n−1) and δ(n) < τ/2 (checked at run time and
in the tests for n ≤ 12), |λ̂| > τ holds exactly for the nonzero eigenvalues. The test
`test_zero_threshold_separates_on_singular_graphs` compares the count against the exact multiplicity k of the
root 0 of the characteristic polynomial.

**Tests without the safety factor.** `test_error_bounds_hold_without_safety_factor` checks every bound **without**
S = 1000 on 127 graphs (random G(n, p) with n ≤ 12 plus structured graphs with repeated or zero eigenvalues)
against the Arb values from `verify/`. The pipeline also verifies exactly the five non-candidate graphs with the
smallest float margin for every n and records their exact margin.

## Graph class

WoW p. 2: "All conjectures are restricted to graphs in which all involved concepts are well defined".
Laplacian eigenvalues, adjacency eigenvalues and the Randić index are defined for every graph, so 129 and 698 are
searched over **all** graphs (a superset of the connected graphs). The average distance is a distance concept, so
143 is searched over connected graphs. A violation that occurs only in a disconnected graph would still be a
counterexample to 129/698 as stated. SWEEP.md would say so explicitly.
