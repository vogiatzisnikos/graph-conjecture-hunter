# TARGETS.md: Result of Phase 0 (target selection)

As of **2026-12-19**, Phase 0 within the 2-hour timebox. Approved by the owner on 2026-12-19.
Addendum the same day: Trevisan et al. 2011 and the survey by Aouchiche & Hansen 2010 were read in full
(placed in `papers/` by the owner).

Conventions: `margin(G) = RHS − LHS`, normalised so that **margin < 0 ⇔ violation**. The quotations below are taken
verbatim from the full text indicated in each case. Anything that comes only from secondary sources or search
snippets is explicitly marked as such.

---

## Overview

| Role | Conjecture | Class | Invariants | Status |
|---|---|---|---|---|
| **Main target** | Radenković–Gutman: among all trees with n vertices, the path P_n has the smallest Laplacian energy | trees | Laplacian eigenvalues (energy) | no published refutation found as of 2026-12-19 |
| Backup | Graffiti 195: largest adjacency eigenvalue ≤ max. number of vertices at even distance | connected + ΣD ≤ ΣE | λ₁(A), distance parities | no published refutation found as of 2026-12-19 |
| Benchmark | Graffiti 197: −λ_{n−1}(A) ≤ range of the eigenvalues of the gravity matrix | connected + ΣD ≤ ΣE | adjacency + gravity spectrum | refuted (Roucairol & Cazenave 2024), counterexamples C₁₇, C₂₁ |

**Why this main target:**
- It can be explained in one sentence.
- The original source is available in full text and is stated unambiguously.
- The definition is undisputed (unlike several Graffiti conjectures, see below).
- The search space (trees) can be enumerated completely with `gentreeg` well beyond the known verified range (secured
  n ≤ 18); n = 24 has about 39 million trees.
- Exact verification (integer characteristic polynomial + Arb root isolation) fits the planned architecture exactly.
- Only the "path" half is still open; the "star" half is proved. The partial results (diameter ≤ 4, few internal
  vertices) tell the heuristic *where* a counterexample could still lie at all.

**Honest assessment:** The conjecture has been known since 2007 and has been checked completely up to n = 18
(Trevisan et al. 2011, confirmed in the full text). Several papers have proved subclasses. A counterexample is
**unlikely**. What is realistically achievable is a new, honestly documented statement "no counterexample among all
trees up to n = N" with N > 18, complemented by logged heuristic runs for larger n.

---

## 1. Main target: Radenković–Gutman, the path minimises the Laplacian energy among trees

**In one sentence:** Among all trees with the same number of vertices, the path has the smallest Laplacian energy,
i.e. the smallest total deviation of the Laplacian eigenvalues from their mean.

### Verbatim text of the source
S. Radenković, I. Gutman, *Total π-electron energy and Laplacian energy: How far the analogy goes?*,
J. Serb. Chem. Soc. **72** (12) (2007) 1343–1350, DOI [10.2298/JSC0712343R](https://doi.org/10.2298/JSC0712343R)
(full-text PDF: <https://doiserbia.nb.rs/ft.aspx?id=0352-51390712343R>). Read in full, p. 1344 and pp. 1347–1348.

- Definition, eq. (2), p. 1344: `LE = Σ_{i=1}^{n} | μ_i − 2m/n |`, "where µ1, µ2, …, µn are the Laplacian
  eigenvalues, m is the number of edges and n the number of vertices".
- p. 1347: "It was found now (by means of a computer-aided systematic search of all trees with n up to 17) that a
  relation opposite to (3) holds for the Laplacian energy, viz.: LE(Pn) > LE(Tn) > LE(Sn) (4)"
- p. 1348: "**Rule 2.** Among the n-vertex trees, the path Pn has the smallest Laplacian energy. […] Rule 2 holds for
  all n ≥ 4, and in a trivial manner also for n = 1,2,3."

> ⚠️ Eq. (4) is printed with ">" in the source. This contradicts Rule 1 and Rule 2 in the same text; the
> authoritative statement is **Rule 2**. In the follow-up literature it is called a "Conjecture". Ganie, Rather,
> Pirzada (arXiv 2107.09162, intro, Conjecture 1) state it verbatim: "Let T be a tree on n vertices. Then
> LE(P_n) ≤ LE(T) ≤ LE(S_n)." Our form follows from this.

### Normalised form
- Invariants: `LE(T) = Σ_i |μ_i(L(T)) − d̄|` with `d̄ = 2m/n = 2(n−1)/n` (rational for trees).
- Inequality: `LE(P_n) ≤ LE(T)`
- **margin(T) = LE(T) − LE(P_n)**, margin < 0 ⇔ counterexample. For T ≅ P_n the margin is 0, which is not a
  violation.
- Preconditions: T is a tree (connected, m = n − 1), n ≥ 4.
- Equality special case: a T ≇ P_n with LE(T) = LE(P_n) would *not* be a counterexample to the ≤ form, but it would
  be one to "P_n has *the* smallest" in the sense of uniqueness. Verification yields `UNDECIDED` in that case,
  followed by an exact equality test. Report separately, never count as a counterexample.
- Note for the verifier: μ_i = d̄ is possible (rational root of the polynomial). This can be checked exactly by
  substituting d̄ into the characteristic polynomial (Fraction), so that |·| is cleanly 0 at that point.

### Known state
| Result | Source | Read? |
|---|---|---|
| Star half LE(T) ≤ LE(S_n) proved | Fritscher, Hoppen, Rocha, Trevisan, LAA 435 (2011) 371–399; see also arXiv 1205.6487 | 1205.6487 intro read ("the star S_n is the n-vertex tree with maximum Laplacian energy") |
| Path half open, proved for diameter 3 (Thm. 4); all trees with < 19 vertices checked computationally | Trevisan, Carvalho, Del Vecchio, Vinagre, Appl. Math. Lett. 24 (2011) 918–923, doi:10.1016/j.aml.2010.12.050 | **full text read** (`papers/AML3477.pdf`, 2026-12-19) |
| Diameter 4 and 5 with a perfect matching | Chang, Deng, MATCH 68 (2012) 767–776 | only cited |
| **Diameter 4 completely**; sufficient: number of non-pendant vertices s ≤ 9n/25 − 2 | Ganie, Rather, Pirzada, arXiv 2107.09162 (DMAA 14 (2022) 2250009) | intro and abstract read: "as a whole the left hand inequality of the Conjecture 1 is still open" |
| Subclasses with diameter 5 | Maryam, Rahim, Hussain, EJGTA (ejgta.org/…/2155) | snippet only |
| 2026: related p-energy results, explicitly **no** solution | Liu, Tang, arXiv 2606.30996 (v1, 2026-06-30) | parts read, Remark 3.12 only via summary |

**Known completely verified range:**
- **Secured: n ≤ 18** (Trevisan et al. 2011, full text read on 2026-12-19). Documented in two places:
  - Introduction, p. 919: "Using the set of trees available in Brendan McKay's web page […], we computed the spectrum
    and the Laplacian spectrum of all trees with less than 19 vertices. […] it is possible to reproduce Radenković
    and Gutman's experiment and verify that for all the trees in the data base, the path has minimum Laplacian
    energy and the star has maximum Laplacian energy."
  - Proof of Thm. 4, p. 922: "Our experiments (and also those of Radenković and Gutman [4]) show that this result
    is true for all values of n ≤ 18."
  - Caveat: the check was a numerical computation over a database. Whether the arithmetic was exact or certified is
    not stated in the text.
- Primary source: n ≤ 17 (Radenković & Gutman, p. 1347). Trevisan et al., by contrast, write that R&G computed "all
  trees up to 14 vertices". That matches Fig. 2 in R&G (n = 2…14), while R&G themselves state n ≤ 17 for relation (4).
  The difference does not matter for us, because 18 > 17.
- I found no larger bound for the path conjecture. Caution: the "n ≤ 20" in Jacobs, Oliveira, Trevisan
  (arXiv 1609.04579) concerns a *different* theorem about Laplacian eigenvalues of trees and is **not** a bound here.

### From which n to search?
- **Complete (gentreeg):** n = 4…18 only as regression / cross-check with the literature. **New is n = 19…24**
  (number of trees: 317 955 / 823 065 / 2 144 505 / 5 623 756 / 14 828 074 / 39 299 897), with batched
  `numpy.eigvalsh` in minutes up to about 1 h. n = 25 (about 1.05·10⁸) and n = 26 (about 2.8·10⁸) are optionally
  possible overnight.
- **Heuristic:** n = 25…200. Theory narrows the range: a counterexample has **diameter ≥ 5** (Ganie et al.) and
  **s > 9n/25 − 2** non-pendant vertices, so it is "path-like with branches" rather than star-like. Starting points:
  P_n with local re-attachments (leaf moves, subtree prune and regraft). All moves stay within the class of trees.
- **Numerics:** for large n, LE(T) and LE(P_n) are close for the "near-paths". Candidates with |margin| < ε go to
  the Arb verifier with increasing precision.

### Result of the complete search (Phase 2, 2026-12-19; n = 26 and 27 added 2026-12-20)

**No counterexample among all trees with n ≤ 27 vertices**, for n ≥ 4. That is 1 198 533 052 trees of sizes 19…27 in
total, plus all smaller ones. Raw data: `results/radenkovic_gutman_complete.jsonl`, table:
`results/radenkovic_gutman_complete.md`, justification of rigour: `RIGOR.md`.

- **Completeness:** `gentreeg` (nauty); the number of trees matches OEIS A000055 for every n.
- **Filter:** float64 with the rigorous bound ε(n) (1.3·10⁻¹⁰ at n = 4 up to 2.4·10⁻⁷ at n = 27). All trees with
  margin < ε(n) were checked exactly with `verify/`. That was exactly one tree per n, namely P_n itself, with margin
  exactly 0.
- **n ≤ 18:** reproduces the finding of Trevisan et al. 2011, here additionally secured exactly. **New is
  n = 19…27.**
- **Smallest margin of a non-path (exact):** rises from 0.1716 (n = 4) and stays stable at about 0.3275 from n ≈ 13
  on ([0.327537051586406 ± 5.1·10⁻¹⁶] at n = 25, [0.327593585108324 ± 1.3·10⁻¹⁶] at
  n = 26, [0.327545205556192 ± 1.4·10⁻¹⁶] at n = 27). So for the main target there is no sign of an approach to 0.
- **Runtime:** 12 processes; n = 24 took 241 s, n = 25 took 692 s, i.e. about 150 000 trees/s. n = 26
  (279 793 450 trees) took 1972 s, partly sharing the CPU with the Graffiti sweep. n = 27
  (751 065 460 trees) took 5472 s of wall time while the machine was awake (it was suspended for about 10 h
  during the run; the monotonic clock used for timing does not count suspend).

### Search log (2026-12-19)
- Full text read: original source (JSCS 2007, PDF locally via `pdftotext`), arXiv 2107.09162 (intro, Thm. 4.1/4.2,
  Cor. 3.5), arXiv 1205.6487 (intro), arXiv 2606.30996 (sections 1–3.2, rest via summary).
- **"Cited by":** Semantic Scholar API, all 53 citations of the original paper up to 2026 screened (titles).
  No title suggests a refutation or a complete proof. Relevant hits: 2107.09162, "The Laplacian energy of diameter 4
  trees" (2019), "Laplacian energy of trees with at most 10 vertices" (2018), "On Radenković and Gutman conjecture
  for certain classes of trees", 2606.30996.
- Web searches: "Radenković Gutman conjecture path maximal/minimal Laplacian energy among trees proof", ""Laplacian
  energy" trees path minimal conjecture counterexample OR refuted OR "verified for all trees"" (extended),
  "… "20 vertices" OR "n ≤ 20" …", "… "second-smallest Laplacian energy" P_n(2)". No counterexample, no complete
  proof.
- arXiv API (abs:"Laplacian energy" AND abs:tree, abs:"Radenkovic", sorted by date descending): nothing newer than
  2606.30996.
- Addendum 2026-12-19: Trevisan et al. 2011 read in full (PDF provided by the owner in `papers/`).
- Not reachable: MathSciNet/zbMATH (not attempted / no access), Google Scholar (no direct access).
- **Result: no published refutation found as of 2026-12-19.**

---

## 2. Backup candidate: Graffiti 195

Only to be used if the main target turns out to be refuted or unsuitable during Phase 0, or after consultation.

**In one sentence:** In every connected graph that has in total at most as many vertex pairs at odd distance as at
even distance, the largest eigenvalue is at most the largest number of vertices that lie at even distance from a
single vertex.

### Verbatim text of the source
S. Fajtlowicz, *Written on the Wall* (Graffiti conjecture list, July 2004 version, PDF "conj.dvi", 216 pp.). Copy in
the repository of the authors of 2409.18626: `github.com/RoucairolMilo/refutation-COCOON2022/wow-july2004.pdf`. Read
as rendered page images.
- p. 70: "**195.** The maximum eigenvalue ≤ maximum of E."
- p. 69, section heading for 181–204: "Conjectures for connected graphs in which the sum of components of D
  is ≤ the sum of components of E (181:204) where E and D are vectors defined in 96."
- p. 44: "**96.** Let E (D) be the vector whose ith component is the number of vertices at even (odd) distance from
  the ith vertex."

### Normalised form
- `E(v) = #{u : d(u,v) even}` (including u = v with distance 0, interpretation), `D(v) = #{u : d(u,v) odd}`.
- Preconditions: connected, `Σ_v D(v) ≤ Σ_v E(v)`.
- **margin(G) = max_v E(v) − λ₁(A(G))**, where λ₁ is the largest adjacency eigenvalue ("eigenvalue" without
  qualifier refers to the adjacency matrix in WoW, cf. p. 52).
- Equality occurs, e.g. for C₄ (λ₁ = 2 = max E). Equality must therefore be detected exactly (substitute the integer
  max E into the characteristic polynomial).

### Known state
- WoW p. 46: Faber and his students Brewster and Dinneen tested "all at most 10 vertex graphs" (Faber) by the same
  means. **195 is in the list of those "which passed their test".** That Brewster/Dinneen also checked exactly up to
  10 vertices is my interpretation and not documented verbatim.
- Roucairol & Cazenave (arXiv 2409.18626v1, ECAI 2025 version, Table 1): status "O" (open), 8 search algorithms,
  graphs up to size 50, **no counterexample** in 15 min per algorithm. That is a heuristic, not a bound.
- **Survey Aouchiche & Hansen**, LAA 432 (2010) 2293–2322, doi:10.1016/j.laa.2009.06.015, **full text read**
  (`papers/1-s2.0-S0024379509003061-main.pdf`, 2026-12-19).
  - Table 6, p. 2318, section "If Σ_{v∈V} Od(v) ⩽ Σ_{v∈V} Ev(v)": "195 λ1 ⩽ max(Ev) O", i.e. status
    **O = open**.
  - According to p. 2312 the table summarises "the Graffiti conjectures concerning graph spectra, according to the
    Written on the Wall file [50]". The status O therefore reflects the WoW state and is not an independent check.
  - Definitions, p. 2319: "The odd vector Od […] (resp. even vector Ev […]) […] is the number of vertices at odd
    (resp. even) distances from v". Whether v itself counts is left open by the survey as well.
  - Conclusion: statement and precondition agree with WoW; nothing changes in the normalised form.
- Search: "Graffiti conjecture 195 …", arXiv API `abs:Graffiti`. No paper on 195 found.
- **Result: no published refutation found as of 2026-12-19.**

### From which n to search?
- geng `-c` n ≤ 10 as a cross-check (should find nothing according to WoW).
- n = 11 (about 10⁹ connected graphs) is borderline, only after a runtime test.
- Then heuristic from n = 12. Interesting is the almost regular region with diameter 2 and degree ≈ n/2, where both
  sides are about n/2.

---

## 3. Benchmark (already refuted): Graffiti 197

### Verbatim text of the source
- *Written on the Wall*, p. 71: "**197.** - 2-nd smallest eigenvalue ≤ range of eigenvalues of the gravity matrix."
  Section 181:204 as above: **connected and ΣD ≤ ΣE**.
- Gravity matrix, WoW p. 52: "the matrix indexed by vertices of G whose (u,v)-th entry is 0 if u = v or there is no
  path joining u to v, and otherwise it is (1/(n-1))(deg(u)*deg(v)/d(u,v))".
- Refutation: M. Roucairol, T. Cazenave, *Refutation of Spectral Graph Theory Conjectures with Search Algorithms*,
  arXiv [2409.18626](https://arxiv.org/abs/2409.18626) v1 (2024-09-27), ECAI 2025 version
  (<https://www.lamsade.dauphine.fr/~cazenave/papers/ConjectureRefutationECAI2025.pdf>), sect. 5.1: "our algorithms
  find a counterexample with the cycle of length 17". Stated are "λ_{n−1} ≈ −1.9659, and the range of eigenvalues of
  the gravity matrix is approximately 1.7035" as well as "Cycles of size 21 and 25 also refute Graffiti 197".

### ⚠️ Formalisation traps (found in the full text, central to the project)
1. **The "-" is a minus sign.** The paper's version "2nd smallest eigenvalue ≤ range …" is **not violated at all**
   with the paper's own numbers (−1.9659 ≤ 1.7035). What is meant is **−λ_{n−1} ≤ range**, cf. the same pattern in
   WoW 199 and 207 ("- smallest eigenvalue ≤ …"). Then 1.9659 > 1.7035, i.e. a violation.
2. **The precondition ΣD ≤ ΣE is missing in the paper**, but it explains the paper's pattern "cycles of size 1+4n":
   - C_{4k+1}: maximum distance 2k is even, so E(v) = 2k+1 > D(v) = 2k. Precondition satisfied.
   - C_{4k+3}: D(v) = 2k+2 > E(v) = 2k+1. Precondition violated.
   - That is why e.g. C₁₅ is **not** a valid counterexample despite a negative raw margin. Exactly this trap
     (checking a precondition that the source does not mention) is what the verifier is meant to cover.
3. **"2-nd smallest" with or without multiplicity?** In C₁₇ the smallest eigenvalue is double. With multiplicity,
   λ_{n−1} = 2cos(16π/17) ≈ −1.9659 and there is a violation. With the second smallest *distinct* value ≈ −1.7004 the
   margin is +0.0031, i.e. **no** violation. **C₂₁ violates under both readings.**
4. **"range":** Roucairol & Cazenave use the usual range max − min. The survey by Aouchiche & Hansen defines "range"
   as the number of distinct values. Under that definition Roucairol & Cazenave find **no** counterexample to 197.
5. **Confirmation by the survey** (full text read on 2026-12-19):
   - Table 6, p. 2318, section "If Σ_{v∈V} Od(v) ⩽ Σ_{v∈V} Ev(v)": "197 −λn−1 ⩽ Rg(Λ(Gr)) O". This **confirms the
     minus sign and the precondition** (points 1 and 2).
   - p. 2312: "The range Rg(Vec) of the vector Vec is the number of its distinct entries. The scope Sp(Vec) is the
     difference between its maximum and minimum values". The survey thus formalises 197 with the *number* of distinct
     values. Our reading (max − min, i.e. Sp in the survey's notation) follows Roucairol & Cazenave and the wording
     "range" in WoW. This remains a **documented interpretation decision**.
   - p. 2319: the survey defines the gravity matrix as "Gr_uv = (d(u) · d(v) · d(u, v))", without the factor 1/(n−1)
     and *times* instead of *divided by* d(u,v). This deviates from WoW p. 52. We follow WoW, as does the erratum of
     Roucairol & Cazenave.
6. **Does v itself count in E(v)?** (found in Phase 1 on 2026-12-19) WoW no. 96 and the survey only say "number of
   vertices at even distance". Distance 0 is even, so v belongs to it ("inclusive"). The code of Roucairol &
   Cazenave does **not** count v: `even_vec` in `refutationGBR/src/models/conjectures/invariants.rs` checks
   `if vert != vert2`. Consequences:
   - Inclusive, **every even cycle has ΣD = ΣE**, so the precondition is satisfied. **C₁₆ then violates both
     eigenvalue readings**, with exactly certified margin [−0.0598225570860656 ± 2.5e-17]. So under the inclusive
     convention C₁₆ is the smallest cycle that is a counterexample.
   - Exclusive, ΣE = 112 < ΣD = 128, so C₁₆ fails the precondition. Then C₁₇ is the smallest cycle, as published.
   - In favour of the inclusive reading: WoW 322 ("Inverse Even" = Σ 1/Ev(v)) would otherwise be a division by zero
     for K₂.
   - C₁₆ is not mentioned in the sources read. 197 is already refuted anyway, so we claim **no new refutation**, only
     a convention-dependent smaller cycle.

**Our normalised form (implemented in `conjectures/graffiti_197.py`):**
- `margin(G) = (max spec Gr − min spec Gr) + λ(A)`, where λ is, depending on the reading, the second smallest
  adjacency eigenvalue *with* multiplicity (`mult`) or the second smallest *distinct* one (`distinct`).
- Common preconditions: connected, n ≥ 2. Per reading, ΣD ≤ ΣE is added, with E(v) excluding v (`excl`) or
  including v (`incl`).
- This gives **four readings**: `mult_excl` (primary, reproduces Roucairol & Cazenave), `distinct_excl`,
  `mult_incl` and `distinct_incl`.
- Gr has rational entries. Multiplied by the common denominator it becomes an integer matrix, so an exact
  characteristic polynomial over ℤ is possible here too.

### Recomputation (Phase 0, throwaway computation)
The computation was a single stdlib expression in the scratchpad and is **not project code**. It uses the analytic
circulant formula, so it is float only and was not yet exactly verified.

| Graph | ΣD ≤ ΣE? | λ_{n−1} (with mult.) | 2nd distinct EV | range(Gr) | margin (with mult.) | margin (distinct) |
|---|---|---|---|---|---|---|
| C₁₃ | yes | −1.9419 | −1.4970 | 2.0910 | +0.149 | +0.594 |
| C₁₅ | **no** | −1.9563 | −1.6180 | 1.8743 | −0.082 (invalid) | +0.256 |
| C₁₆ | incl. only | −1.8478 | −1.8478 | 1.7879 | −0.060 | −0.060 |
| **C₁₇** | yes | −1.9659 | −1.7004 | **1.7035** | **−0.262** | +0.003 |
| **C₂₁** | yes | −1.9777 | −1.8019 | 1.4478 | **−0.530** | **−0.354** |
| C₂₅ | yes | −1.9842 | −1.8596 | 1.2648 | −0.719 | −0.595 |

The paper's values (−1.9659 and 1.7035) are reproduced.

The C₁₆ row was added in Phase 1 and is exactly verified. The C₁₅ "ΣD ≤ ΣE?" column holds for both conventions.

**Benchmark graphs** (exactly verified since Phase 1, stored in `counterexamples/graffiti_197/`, re-checkable with
`make verify`):

| Graph | `mult_excl` | `distinct_excl` | `mult_incl` | `distinct_incl` | Role |
|---|---|---|---|---|---|
| **C₁₇** | counterexample | holds | counterexample | holds | demo case, the published counterexample |
| **C₂₁** | counterexample | counterexample | counterexample | counterexample | robust in all four readings |
| **C₁₆** | precondition violated | precondition violated | counterexample | counterexample | shows the dependence on the convention |

**Negative cases for the regression tests:** C₁₃ (margin > 0), C₁₅ (precondition violated in both conventions) and
C₁₇ + C₃ (not connected).

A second benchmark was deliberately **not** included. The candidates (Graffiti 29/30/289/301 from 2409.18626,
Wagner's AGX conjecture λ₁ + μ ≥ √(n−1) + 1) have not been checked in full text against WoW or the original source.
197 in particular shows that the paper formulations must not be adopted unchecked.

---

## 4. Rejected candidates

| Candidate | Reason |
|---|---|
| Graffiti 284 (WOW-284, δ* ≤ −λ_min(D), girth ≥ 5) | **Refuted**: Petkov, arXiv 2607.27452v3 (2026-12-15), Hoffman–Singleton graph and induced subgraphs from 38 vertices (abstract and parts of the full text via subagent) |
| Elphick–Farber–Goldberg–Wocjan s⁺, s⁻ ≥ n−1 | Proof claimed: Liu, Tang, Zhang, arXiv 2607.18031 (snippet only, not read). Also heavily contested |
| Brouwer's conjecture (Σ of the k largest Laplacian EVs ≤ m + k(k+1)/2) | Proof claimed (Kothari–Tudose 2026, not read, unconfirmed). Checked up to n ≤ 10/11. Numerous RL attacks (Wagner framework). High competition, little added value |
| Graffiti 322, 290 | Definition dispute ("range" / "gravity") according to the erratum of 2409.18626, sect. 5.2. High risk of misformalisation |
| Graffiti 197 | Already refuted, hence benchmark |
| AGX: λ₁·π ≤ n−1, a·π ≥ …, λ₁ − α ≥ √(n−1) − n + 1, R + α ≤ n − 1 + √(n−1); Liu et al. M₂^m tree conjectures | Refuted in 2023 according to Vito & Stefanus (arXiv 2306.07956v2, abstract) ("refutes six open conjectures") |
| AGX λ₁ + μ ≥ √(n−1) + 1; Favaron λ₂ ≤ Hc | Already refuted (Wagner 2021 / Roucairol & Cazenave), at most a benchmark |
| Radenković–Gutman Rule 6 (P_n(2) has the second smallest LE, n ≥ 13) | Correlated with the main target, so not an independent backup. Status not researched |
| TxGraffiti conjectures (arXiv 2409.19379) | Not checked in full text. Mostly NP-hard invariants (independence, domination), does not fit spectral/topological |
| Erdős / OEIS problems | Non-goal of the project |

---

## 5. Overall search log (2026-12-19)

**Read in full text:**
- arXiv 2409.18626v1 (HTML, via subagent)
- ECAI 2025 PDF by Roucairol & Cazenave (local, `pdftotext`, sect. 5 and Table 1)
- *Written on the Wall* (July 2004, page images pp. 40, 44, 46, 52, 62, 69–71)
- Radenković & Gutman 2007 (local, `pdftotext`)
- arXiv 2107.09162 (parts, via subagent)
- arXiv 1205.6487 (intro, via subagent)
- arXiv 2606.30996 (parts, via subagent)
- arXiv 2607.27452v3 (first ~40k characters, via subagent)
- arXiv 2306.07956v2 (sect. IV, via subagent)
- **Addendum 2026-12-19:** Trevisan et al., AML 24 (2011) 918–923, read completely (`papers/AML3477.pdf`, via
  `pdftotext`)
- **Addendum 2026-12-19:** Aouchiche & Hansen, LAA 432 (2010) 2293–2322, read: Table 6 and the definitions in the
  appendix, pp. 2312–2319 (`papers/1-s2.0-S0024379509003061-main.pdf`). Both PDFs were provided by the owner because
  ScienceDirect (HTTP 403) and GERAD (no PDF) were not reachable.

**Not reachable:**
- ECAI PDF via WebFetch (binary data, therefore extracted locally)

**Web searches:**
- Graffiti 197 counterexample
- Elphick-Farber-Goldberg-Wocjan s⁺ status
- Radenković–Gutman path Laplacian energy proof
- Brouwer conjecture verified/counterexample
- Laplacian energy trees counterexample/verified (extended)
- … "20 vertices"
- Aouchiche–Hansen survey GERAD
- Graffiti 195 …
- "second-smallest Laplacian energy" P_n(2)

**APIs:**
- Semantic Scholar: citations of DOI 10.2298/JSC0712343R (53 hits screened)
- arXiv API: `abs:"Laplacian energy" AND abs:tree`, `abs:Graffiti`, `abs:"Radenkovic"`, sorted by date descending

**Not used:** MathSciNet and zbMATH. Google Scholar "cited by" was replaced by Semantic Scholar.

**Time spent on Phase 0:** about 1.5–2 h.

---

*(Phase 0 ended here with a stop; Phase 1 started only after the owner's approval.)*
