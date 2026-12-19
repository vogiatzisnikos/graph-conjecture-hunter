# RIGOR.md: Warum „kein Gegenbeispiel bis n = N“ für das Hauptziel belastbar ist

Gilt für die vollständige Suche zur Vermutung von Radenković–Gutman: LE(P_n) ≤ LE(T) für alle Bäume T mit n Knoten.
Die Suche selbst steckt in `search/complete_trees.py`, die Orchestrierung in `pipeline/complete_trees.py`, die
Ergebnisse liegen in `results/`.

Wir schreiben „kein Gegenbeispiel unter allen Bäumen mit n Knoten“ nur dann, wenn **alle drei** Bedingungen gelten:

1. **Vollständigkeit.** `gentreeg` (nauty) erzeugt jeden Baum mit n Knoten genau einmal bis auf Isomorphie. Wir
   zählen die erzeugten Bäume und vergleichen mit OEIS A000055(n). Weicht die Zahl ab, gibt es keine Aussage. Bei
   paralleler Ausführung über `res/mod` werden die Zählungen der Teilmengen addiert. Ein Test prüft, dass die
   Teilmengen disjunkt sind und zusammen alles abdecken.
2. **Float-Filter mit bewiesener Fehlerschranke.** Für jeden Baum berechnen wir
   `m̂(T) = LÊ(T) − LÊ(P_n)` in float64 (gebündeltes `numpy.linalg.eigvalsh`, LAPACK). Jeder Baum mit
   `m̂(T) < ε(n)` geht in die exakte Prüfung (3). Dasselbe gilt für jeden Baum mit nicht-endlichem Wert. Gilt
   `|m̂(T) − m(T)| < ε(n)` für alle T, dann landet jeder Baum mit wahrer Marge m(T) < 0 sicher in (3).
3. **Exakte Prüfung.** `verify/` berechnet das charakteristische Polynom über ℤ und isoliert die Nullstellen mit
   Arb. Ein Kandidat gilt nur dann als „hält“, wenn das Arb-Intervall der Marge vollständig ≥ 0 liegt oder die Marge
   exakt 0 ist. Exakt 0 bedeutet: dasselbe Laplace-Polynom wie P_n, also T ≅ P_n. Ein `UNDECIDED` oder
   `COUNTEREXAMPLE` hebt die Aussage für dieses n auf.

## Fehlerschranke ε(n)

u = 2⁻⁵³ ist die Rundungseinheit von IEEE-double. Die Schranke wird in `search/complete_trees.py` berechnet
(`le_error_bound`, `epsilon`).

**Eigenwerte.** Die Laplace-Matrix L hat ganzzahlige Einträge mit Betrag ≤ n und ist in float64 exakt darstellbar.
Der symmetrische Eigenlöser von LAPACK ist rückwärtsstabil. Die berechneten Eigenwerte μ̂_i sind also die exakten
Eigenwerte von L + E mit ‖E‖₂ ≤ p(n)·u·‖L‖₂ (LAPACK Users' Guide, 3. Aufl., Abschn. 4.7; Golub & Van Loan,
Abschn. 8.3/8.4). Nach Weyl gilt `|μ̂_i − μ_i| ≤ ‖E‖₂` für die sortierten Eigenwerte. Dabei verwenden wir:

- **‖L‖₂ ≤ 2Δ ≤ 2(n−1).** Die Gershgorin-Kreise sind [d_v − d_v, d_v + d_v].
- **p(n) := n².** LAPACK beschreibt p(n) nur als „modestly growing function“, in seinen eigenen Fehlerschranken
  rechnet es praktisch mit p(n) ≈ 1. n² ist bewusst pessimistisch.

Also gilt `δ_eig = n² · u · 2(n−1)` pro Eigenwert.

**Laplace-Energie.** `LE = Σ_i |μ_i − d̄|` mit d̄ = 2(n−1)/n.
- d̄ wird einmal gerundet: Fehler ≤ 2u.
- |·| ist 1-Lipschitz, also verschiebt jeder Summand sich durch Eigenwert- und d̄-Fehler um höchstens `δ_eig + 2u`.
- Subtraktion und Betrag: Summand ≤ 2n, relativer Fehler ≤ u, also ≤ 2n·u.
- Rekursive Summation von n nichtnegativen Termen, jeder ≤ 2n: Fehler ≤ n·u·Σ ≤ 2n³·u.

Insgesamt:

    B(n) = n · (δ_eig + 2u + 2n·u) + 2n³·u          (le_error_bound)

LÊ(P_n) wird aus der geschlossenen Form μ_k = 2 − 2cos(πk/n) berechnet. Deren Fehler (wenige ulp pro Term) ist viel
kleiner als B(n), deshalb setzen wir für den Pfad ebenfalls B(n) an. Die letzte Subtraktion hat |m| ≤ 4n², also einen
Fehler ≤ 4n²·u. Damit:

    |m̂ − m| ≤ 2·B(n) + 4n²·u,        ε(n) := S · (2·B(n) + 4n²·u)   mit Sicherheitsfaktor S = 1000.

| n | ε(n) |
|---|---|
| 12 | 9.3e-9 |
| 18 | 4.7e-8 |
| 24 | 1.5e-7 |

**Empirische Gegenprobe.**
- Bei jedem Lauf werden alle exakt verifizierten Bäume verglichen: die Kandidaten und zusätzlich die 5 kleinsten
  Nicht-Pfade pro n. Für jeden wird der Abstand |Float − Arb-Mittelpunkt| protokolliert (`max float err / ε` in
  `results/radenkovic_gutman_complete.md`). Bisher liegt dieser Wert bei etwa 10⁻⁶·ε oder darunter.
- Der Test `test_float_error_within_bound_without_safety_factor` prüft auf Zufallsbäumen mit n bis 45, dass der Fehler
  schon **ohne** Sicherheitsfaktor unter B(n) liegt.

## Annahmen (ehrlich benannt)

- **LAPACK-Fehlermodell.** Die Rückwärtsstabilität von `eigvalsh` (OpenBLAS/LAPACK aus dem numpy-Wheel) ist ein
  Standardresultat der numerischen linearen Algebra, die konkrete Implementierung ist aber nicht formal verifiziert.
  Dagegen sichern ab: das pessimistische p(n) = n², der Faktor S = 1000 und die empirische Gegenprobe. Wer gar
  keiner Gleitkomma-Annahme trauen will, müsste alle Bäume exakt prüfen. Das kostet etwa 10 ms pro Baum gegenüber
  etwa 20 µs, ist also rund 500-mal teurer.
- **Korrektheit von gentreeg.** Abgesichert über den Abgleich mit A000055. Eine Zählung, die stimmt, schließt
  Duplikate bei gleichzeitig fehlenden Bäumen nicht aus. In den Tests prüfen wir für n ≤ 13 zusätzlich, dass die
  erzeugten Bäume paarweise nicht isomorph sind.
- **Exakter Verifier.** FLINT/Arb (python-flint 0.9.0, FLINT 3.6.0) wird als korrekt vorausgesetzt.

## Abstand zur Schranke (zur Einordnung, kein Teil des Arguments)

Die kleinste Marge eines Nicht-Pfads liegt für n ≤ 12 zwischen etwa 0.17 und 0.33, ist also um viele
Größenordnungen größer als ε(n). Praktisch fällt deshalb pro n nur P_n selbst unter ε, mit exakt Marge 0.
