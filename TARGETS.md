# TARGETS.md: Ergebnis von Phase 0 (Ziel-Auswahl)

Stand: **2026-12-19**, Phase 0 innerhalb der 2-h-Timebox. Freigabe durch den Owner erteilt am 2026-12-19.
Nachtrag am selben Tag: Trevisan et al. 2011 und der Survey von Aouchiche & Hansen 2010 wurden im Volltext
gelesen (vom Owner in `papers/` abgelegt).

Konventionen: `margin(G) = RHS − LHS`, normiert so, dass **margin < 0 ⇔ Verletzung**. Die Zitate unten sind wörtlich
aus dem jeweils angegebenen Volltext übernommen. Was nur aus Sekundärquellen oder Snippets stammt, ist ausdrücklich
markiert.

---

## Überblick

| Rolle | Vermutung | Klasse | Invarianten | Status |
|---|---|---|---|---|
| **Hauptziel** | Radenković–Gutman: Unter allen Bäumen mit n Knoten hat der Pfad P_n die kleinste Laplace-Energie | Bäume | Laplace-Eigenwerte (Energie) | bis 2026-12-19 kein publizierter Gegenbeweis gefunden |
| Ersatz | Graffiti 195: größter Adjazenz-Eigenwert ≤ max. Anzahl Knoten in gerader Distanz | zusammenhängend + ΣD ≤ ΣE | λ₁(A), Distanz-Paritäten | bis 2026-12-19 kein publizierter Gegenbeweis gefunden |
| Benchmark | Graffiti 197: −λ_{n−1}(A) ≤ Spannweite der Eigenwerte der Gravity-Matrix | zusammenhängend + ΣD ≤ ΣE | Adjazenz- + Gravity-Spektrum | widerlegt (Roucairol & Cazenave 2024), Gegenbeispiele C₁₇, C₂₁ |

**Begründung der Wahl des Hauptziels:**
- Lässt sich in einem Satz erklären.
- Die Originalquelle liegt im Volltext vor und ist eindeutig formuliert.
- Die Definition ist unstrittig (anders als bei mehreren Graffiti-Vermutungen, siehe unten).
- Der Suchraum Bäume ist mit `gentreeg` deutlich über den bekannten geprüften Bereich (gesichert n ≤ 18) hinaus vollständig
  aufzählbar (n = 24 hat ca. 39 Mio. Bäume).
- Die exakte Verifikation (ganzzahliges charakteristisches Polynom + Arb-Wurzelisolation) passt genau zur
  geplanten Architektur.
- Offen ist bisher nur die „Pfad“-Hälfte. Die „Stern“-Hälfte ist bewiesen. Die Partialresultate (Durchmesser ≤ 4,
  wenige innere Knoten) sagen der Heuristik, *wo* ein Gegenbeispiel überhaupt noch liegen könnte.

**Ehrliche Einschätzung:** Die Vermutung ist seit 2007 bekannt und bis n = 18 vollständig geprüft (Trevisan et al. 2011, im Volltext bestätigt). Mehrere Arbeiten
haben Teilklassen bewiesen. Ein Gegenbeispiel ist **unwahrscheinlich**. Realistisch erreichbar ist eine neue,
ehrlich belegte Aussage „kein Gegenbeispiel unter allen Bäumen bis n = N“ mit N > 18, ergänzt durch protokollierte
Heuristik-Läufe für größere n.

---

## 1. Hauptziel: Radenković–Gutman, Pfad minimiert die Laplace-Energie unter Bäumen

**In einem Satz:** Unter allen Bäumen mit gleich vielen Knoten hat der Pfad die kleinste Laplace-Energie, also die
kleinste Gesamtabweichung der Laplace-Eigenwerte von ihrem Mittelwert.

### Wörtlicher Text der Quelle
S. Radenković, I. Gutman, *Total π-electron energy and Laplacian energy: How far the analogy goes?*,
J. Serb. Chem. Soc. **72** (12) (2007) 1343–1350, DOI [10.2298/JSC0712343R](https://doi.org/10.2298/JSC0712343R)
(Volltext-PDF: <https://doiserbia.nb.rs/ft.aspx?id=0352-51390712343R>). Gelesen im Volltext, S. 1344 und S. 1347–1348.

- Definition, Gl. (2), S. 1344: `LE = Σ_{i=1}^{n} | μ_i − 2m/n |`, „where µ1, µ2, …, µn are the Laplacian
  eigenvalues, m is the number of edges and n the number of vertices“.
- S. 1347: „It was found now (by means of a computer-aided systematic search of all trees with n up to 17) that a
  relation opposite to (3) holds for the Laplacian energy, viz.: LE(Pn) > LE(Tn) > LE(Sn) (4)“
- S. 1348: „**Rule 2.** Among the n-vertex trees, the path Pn has the smallest Laplacian energy. […] Rule 2 holds for
  all n ≥ 4, and in a trivial manner also for n = 1,2,3.“

> ⚠️ Gl. (4) ist in der Quelle mit „>“ gedruckt. Das widerspricht Rule 1 und Rule 2 im selben Text, die
> maßgebliche Aussage ist **Rule 2**. In der Folgeliteratur heißt sie „Conjecture“. Ganie, Rather, Pirzada
> (arXiv 2107.09162, Intro, Conjecture 1) formulieren sie wörtlich: „Let T be a tree on n vertices. Then
> LE(P_n) ≤ LE(T) ≤ LE(S_n).“ Daraus ergibt sich unsere Form.

### Normierte Form
- Invarianten: `LE(T) = Σ_i |μ_i(L(T)) − d̄|` mit `d̄ = 2m/n = 2(n−1)/n` (für Bäume rational).
- Ungleichung: `LE(P_n) ≤ LE(T)`
- **margin(T) = LE(T) − LE(P_n)**, margin < 0 ⇔ Gegenbeispiel. Für T ≅ P_n ist margin = 0, das ist keine
  Verletzung.
- Voraussetzungen: T ist ein Baum (zusammenhängend, m = n − 1), n ≥ 4.
- Sonderfall Gleichheit: Ein T ≇ P_n mit LE(T) = LE(P_n) wäre *kein* Gegenbeispiel zur ≤-Form, wohl aber zu
  „P_n hat *die* kleinste“ im Sinne der Eindeutigkeit. Bei der Verifikation ergibt das `UNDECIDED`, danach folgt
  ein exakter Gleichheitstest. Gesondert melden, nie als Gegenbeispiel werten.
- Hinweis für den Verifier: μ_i = d̄ ist möglich (rationale Nullstelle des Polynoms). Das lässt sich exakt prüfen,
  indem man d̄ ins charakteristische Polynom einsetzt (Fraction), damit |·| an dieser Stelle sauber 0 ist.

### Bekannter Stand
| Ergebnis | Quelle | Gelesen? |
|---|---|---|
| Stern-Hälfte LE(T) ≤ LE(S_n) bewiesen | Fritscher, Hoppen, Rocha, Trevisan, LAA 435 (2011) 371–399; siehe auch arXiv 1205.6487 | 1205.6487 Intro gelesen („the star S_n is the n-vertex tree with maximum Laplacian energy“) |
| Pfad-Hälfte offen, bewiesen für Durchmesser 3 (Thm. 4); alle Bäume mit < 19 Knoten rechnerisch geprüft | Trevisan, Carvalho, Del Vecchio, Vinagre, Appl. Math. Lett. 24 (2011) 918–923, doi:10.1016/j.aml.2010.12.050 | **Volltext gelesen** (`papers/AML3477.pdf`, 2026-12-19) |
| Durchmesser 4 und 5 mit perfektem Matching | Chang, Deng, MATCH 68 (2012) 767–776 | nur zitiert |
| **Durchmesser 4 vollständig**; hinreichend: Anzahl nicht-pendanter Knoten s ≤ 9n/25 − 2 | Ganie, Rather, Pirzada, arXiv 2107.09162 (DMAA 14 (2022) 2250009) | Intro und Abstract gelesen: „as a whole the left hand inequality of the Conjecture 1 is still open“ |
| Teilklassen mit Durchmesser 5 | Maryam, Rahim, Hussain, EJGTA (ejgta.org/…/2155) | nur Snippet |
| 2026: verwandte p-Energie-Resultate, ausdrücklich **keine** Lösung | Liu, Tang, arXiv 2606.30996 (v1, 30.06.2026) | Teile gelesen, Bemerkung 3.12 nur via Zusammenfassung |

**Bekannter vollständig geprüfter Bereich:**
- **Gesichert: n ≤ 18** (Trevisan et al. 2011, Volltext gelesen am 2026-12-19). Belegt an zwei Stellen:
  - Einleitung, S. 919: „Using the set of trees available in Brendan McKay's web page […], we computed the spectrum
    and the Laplacian spectrum of all trees with less than 19 vertices. […] it is possible to reproduce Radenković
    and Gutman's experiment and verify that for all the trees in the data base, the path has minimum Laplacian
    energy and the star has maximum Laplacian energy.“
  - Beweis von Thm. 4, S. 922: „Our experiments (and also those of Radenković and Gutman [4]) show that this result
    is true for all values of n ≤ 18.“
  - Vorbehalt: Die Prüfung war eine numerische Rechnung über eine Datenbank. Ob die Arithmetik exakt oder
    zertifiziert war, steht nicht im Text.
- Primärquelle: n ≤ 17 (Radenković & Gutman, S. 1347). Trevisan et al. schreiben dagegen, R&G hätten „all trees up to
  14 vertices“ berechnet. Das entspricht Abb. 2 bei R&G (n = 2…14), während R&G für Relation (4) selbst n ≤ 17
  angeben. Der Unterschied ist für uns unerheblich, weil 18 > 17.
- Für die Pfad-Vermutung habe ich keine größere Schranke gefunden. Achtung: Die „n ≤ 20“ bei Jacobs, Oliveira,
  Trevisan (arXiv 1609.04579) betrifft einen *anderen* Satz über Laplace-Eigenwerte von Bäumen und ist hier
  **keine** Schranke.

### Ab welchem n suchen?
- **Vollständig (gentreeg):** n = 4…18 nur als Regression bzw. Abgleich mit der Literatur. **Neu ist n = 19…24**
  (Anzahl Bäume: 317 955 / 823 065 / 2 144 505 / 5 623 756 / 14 828 074 / 39 299 897), mit gebündeltem
  `numpy.eigvalsh` in Minuten bis etwa 1 h. n = 25 (ca. 1,05·10⁸) und n = 26 (ca. 2,8·10⁸) sind optional über
  Nacht möglich.
- **Heuristik:** n = 25…200. Die Theorie schränkt den Bereich ein: Ein Gegenbeispiel hat **Durchmesser ≥ 5**
  (Ganie et al.) und **s > 9n/25 − 2** nicht-pendante Knoten, ist also eher „pfadartig mit Verzweigungen“ als
  sternartig. Startpunkte: P_n mit lokalen Umhängungen (Leaf-Moves, Subtree-Prune-and-Regraft). Alle Züge bleiben
  in der Klasse der Bäume.
- **Numerik:** Für großes n liegen LE(T) und LE(P_n) für die „Beinahe-Pfade“ dicht beieinander. Kandidaten mit
  |margin| < ε gehen an den Arb-Verifier mit steigender Präzision.

### Ergebnis der vollständigen Suche (Phase 2, 2026-12-19)

**Kein Gegenbeispiel unter allen Bäumen mit n ≤ 25 Knoten**, für n ≥ 4. Das sind insgesamt 167 674 142 Bäume der
Größen 19…25, dazu alle kleineren. Rohdaten: `results/radenkovic_gutman_complete.jsonl`, Tabelle:
`results/radenkovic_gutman_complete.md`, Begründung der Rigorosität: `RIGOR.md`.

- **Vollständigkeit:** `gentreeg` (nauty), die Zahl der Bäume stimmt für jedes n mit OEIS A000055 überein.
- **Filter:** float64 mit der rigorosen Schranke ε(n) (1.3·10⁻¹⁰ bei n = 4 bis 1.7·10⁻⁷ bei n = 25). Alle Bäume mit
  Marge < ε(n) wurden exakt mit `verify/` geprüft. Das war pro n genau ein Baum, nämlich P_n selbst, mit exakt Marge 0.
- **n ≤ 18:** reproduziert den Befund von Trevisan et al. 2011, bei uns zusätzlich exakt abgesichert. **Neu ist
  n = 19…25.**
- **Kleinste Marge eines Nicht-Pfads (exakt):** steigt von 0.1716 (n = 4) und liegt ab n ≈ 13 stabil bei etwa 0.3275
  ([0.327537051586406 ± 5.1·10⁻¹⁶] bei n = 25). Für das Hauptziel gibt es also keinen Hinweis auf eine Annäherung an 0.
- **Laufzeit:** 12 Prozesse, n = 24 dauerte 241 s, n = 25 dauerte 692 s, also etwa 150 000 Bäume/s. Hochrechnung:
  n = 26 ca. 35 min, n = 27 ca. 1,7 h, n = 28 ca. 5 h.

### Suchprotokoll (2026-12-19)
- Volltext gelesen: Originalquelle (JSCS 2007, PDF lokal per `pdftotext`), arXiv 2107.09162 (Intro, Thm. 4.1/4.2,
  Kor. 3.5), arXiv 1205.6487 (Intro), arXiv 2606.30996 (Abschn. 1–3.2, Rest via Zusammenfassung).
- **„Zitiert von“:** Semantic Scholar API, alle 53 Zitate des Originalpapers bis 2026 gesichtet (Titel).
  Kein Titel deutet auf Widerlegung oder vollständigen Beweis. Relevante Treffer: 2107.09162, „The Laplacian
  energy of diameter 4 trees“ (2019), „Laplacian energy of trees with at most 10 vertices“ (2018), „On Radenković
  and Gutman conjecture for certain classes of trees“, 2606.30996.
- Websuche: „Radenković Gutman conjecture path maximal/minimal Laplacian energy among trees proof“, „"Laplacian
  energy" trees path minimal conjecture counterexample OR refuted OR "verified for all trees"“ (extended),
  „… "20 vertices" OR "n ≤ 20" …“, „… "second-smallest Laplacian energy" P_n(2)“. Kein Gegenbeispiel, kein
  vollständiger Beweis.
- arXiv-API (abs:"Laplacian energy" AND abs:tree, abs:"Radenkovic", absteigend nach Datum): nichts Neueres als
  2606.30996.
- Nachtrag am 2026-12-19: Trevisan et al. 2011 im Volltext gelesen (PDF vom Owner in `papers/`).
- Nicht erreichbar: MathSciNet/zbMATH (nicht versucht bzw. kein Zugang), Google Scholar (kein direkter Zugriff).
- **Ergebnis: bis 2026-12-19 kein publizierter Gegenbeweis gefunden.**

---

## 2. Ersatzkandidat: Graffiti 195

Nur verwenden, wenn sich das Hauptziel noch in Phase 0 als widerlegt oder ungeeignet herausstellt bzw. nach
Rücksprache.

**In einem Satz:** In jedem zusammenhängenden Graphen, in dem es insgesamt höchstens so viele Knotenpaare in
ungerader wie in gerader Distanz gibt, ist der größte Eigenwert höchstens so groß wie die größte Zahl von Knoten,
die von einem einzelnen Knoten aus in gerader Distanz liegen.

### Wörtlicher Text der Quelle
S. Fajtlowicz, *Written on the Wall* (Graffiti-Konjekturenliste, Version Juli 2004, PDF „conj.dvi“, 216 S.). Kopie
im Repo der Autoren von 2409.18626: `github.com/RoucairolMilo/refutation-COCOON2022/wow-july2004.pdf`. Gelesen als
gerenderte Seitenbilder.
- S. 70: „**195.** The maximum eigenvalue ≤ maximum of E.“
- S. 69, Abschnittsüberschrift für 181–204: „Conjectures for connected graphs in which the sum of components of D
  is ≤ the sum of components of E (181:204) where E and D are vectors defined in 96.“
- S. 44: „**96.** Let E (D) be the vector whose ith component is the number of vertices at even (odd) distance from
  the ith vertex.“

### Normierte Form
- `E(v) = #{u : d(u,v) gerade}` (einschließlich u = v mit Distanz 0, Interpretation), `D(v) = #{u : d(u,v)
  ungerade}`.
- Voraussetzungen: zusammenhängend, `Σ_v D(v) ≤ Σ_v E(v)`.
- **margin(G) = max_v E(v) − λ₁(A(G))**, wobei λ₁ der größte Adjazenz-Eigenwert ist („eigenvalue“ ohne Zusatz
  steht in WoW für die Adjazenzmatrix, vgl. S. 52).
- Gleichheit kommt vor, z. B. bei C₄ (λ₁ = 2 = max E). Gleichheit muss also exakt erkannt werden (ganzzahliges
  max E einsetzen ins charakteristische Polynom).

### Bekannter Stand
- WoW S. 46: Faber und seine Studenten Brewster und Dinneen haben „all at most 10 vertex graphs“ (Faber) mit den
  gleichen Mitteln getestet. **195 steht in der Liste „which passed their test“.** Dass Brewster/Dinneen
  ebenfalls genau bis 10 Knoten geprüft haben, ist meine Interpretation und nicht wörtlich belegt.
- Roucairol & Cazenave (arXiv 2409.18626v1, ECAI-2025-Fassung, Tabelle 1): Status „O“ (offen), 8 Suchalgorithmen,
  Graphen bis Größe 50, **kein Gegenbeispiel** in 15 min pro Algorithmus. Das ist eine Heuristik und keine Schranke.
- **Survey Aouchiche & Hansen**, LAA 432 (2010) 2293–2322, doi:10.1016/j.laa.2009.06.015, **Volltext gelesen**
  (`papers/1-s2.0-S0024379509003061-main.pdf`, 2026-12-19).
  - Tabelle 6, S. 2318, Abschnitt „If Σ_{v∈V} Od(v) ⩽ Σ_{v∈V} Ev(v)“: „195 λ1 ⩽ max(Ev) O“, also Status
    **O = open**.
  - Die Tabelle fasst laut S. 2312 „the Graffiti conjectures concerning graph spectra, according to the Written on
    the Wall file [50]“ zusammen. Der Status O spiegelt also den WoW-Stand wider und ist keine eigene Prüfung.
  - Definitionen, S. 2319: „The odd vector Od […] (resp. even vector Ev […]) […] is the number of vertices at odd
    (resp. even) distances from v“. Ob v selbst mitzählt, lässt auch der Survey offen.
  - Fazit: Formulierung und Voraussetzung stimmen mit WoW überein, an der normierten Form ändert sich nichts.
- Suche: „Graffiti conjecture 195 …“, arXiv-API `abs:Graffiti`. Keine Arbeit zu 195 gefunden.
- **Ergebnis: bis 2026-12-19 kein publizierter Gegenbeweis gefunden.**

### Ab welchem n suchen?
- geng `-c` n ≤ 10 als Abgleich (sollte nach WoW nichts finden).
- n = 11 (ca. 10⁹ zusammenhängende Graphen) ist grenzwertig, erst nach einem Laufzeittest.
- Danach Heuristik ab n = 12. Interessant ist der fast reguläre Bereich mit Durchmesser 2 und Grad ≈ n/2, dort
  sind beide Seiten etwa n/2.

---

## 3. Benchmark (bereits widerlegt): Graffiti 197

### Wörtlicher Text der Quelle
- *Written on the Wall*, S. 71: „**197.** - 2-nd smallest eigenvalue ≤ range of eigenvalues of the gravity matrix.“
  Abschnitt 181:204 wie oben: **zusammenhängend und ΣD ≤ ΣE**.
- Gravity-Matrix, WoW S. 52: „the matrix indexed by vertices of G whose (u,v)-th entry is 0 if u = v or there is no
  path joining u to v, and otherwise it is (1/(n-1))(deg(u)*deg(v)/d(u,v))“.
- Widerlegung: M. Roucairol, T. Cazenave, *Refutation of Spectral Graph Theory Conjectures with Search Algorithms*,
  arXiv [2409.18626](https://arxiv.org/abs/2409.18626) v1 (27.09.2024), ECAI-2025-Fassung
  (<https://www.lamsade.dauphine.fr/~cazenave/papers/ConjectureRefutationECAI2025.pdf>), Abschn. 5.1: „our algorithms
  find a counterexample with the cycle of length 17“. Angegeben sind „λ_{n−1} ≈ −1.9659, and the range of
  eigenvalues of the gravity matrix is approximately 1.7035“ sowie „Cycles of size 21 and 25 also refute
  Graffiti 197“.

### ⚠️ Formalisierungsfallen (im Volltext gefunden, für das Projekt zentral)
1. **Das „-“ ist ein Minuszeichen.** Die Paper-Fassung „2nd smallest eigenvalue ≤ range …“ ist mit den eigenen
   Zahlen des Papers (−1.9659 ≤ 1.7035) **gar nicht verletzt**. Gemeint ist **−λ_{n−1} ≤ range**, vgl. das
   gleiche Muster in WoW 199 und 207 („- smallest eigenvalue ≤ …“). Dann gilt 1.9659 > 1.7035, also Verletzung.
2. **Die Voraussetzung ΣD ≤ ΣE fehlt im Paper**, erklärt aber dessen Muster „cycles of size 1+4n“:
   - C_{4k+1}: Maximaldistanz 2k ist gerade, also E(v) = 2k+1 > D(v) = 2k. Voraussetzung erfüllt.
   - C_{4k+3}: D(v) = 2k+2 > E(v) = 2k+1. Voraussetzung verletzt.
   - Deshalb ist z. B. C₁₅ trotz negativer Rohmarge **kein** gültiges Gegenbeispiel. Genau diese Falle (eine
     Voraussetzung prüfen, die die Quelle nicht nennt) soll der Verifier abdecken.
3. **„2-nd smallest“ mit oder ohne Vielfachheit?** Bei C₁₇ ist der kleinste Eigenwert doppelt. Mit Vielfachheit ist
   λ_{n−1} = 2cos(16π/17) ≈ −1.9659 und es liegt eine Verletzung vor. Mit dem zweitkleinsten *verschiedenen* Wert
   ≈ −1.7004 ist die Marge +0.0031, also **keine** Verletzung. **C₂₁ verletzt unter beiden Lesarten.**
4. **„range“:** Roucairol & Cazenave verwenden die übliche Spannweite max − min. Der Survey von Aouchiche & Hansen
   definiert „range“ als Anzahl der verschiedenen Werte. Unter dieser Definition finden Roucairol & Cazenave **kein**
   Gegenbeispiel zu 197.
5. **Bestätigung durch den Survey** (Volltext gelesen am 2026-12-19):
   - Tabelle 6, S. 2318, Abschnitt „If Σ_{v∈V} Od(v) ⩽ Σ_{v∈V} Ev(v)“: „197 −λn−1 ⩽ Rg(Λ(Gr)) O“. Das
     **bestätigt das Minuszeichen und die Voraussetzung** (Punkte 1 und 2).
   - S. 2312: „The range Rg(Vec) of the vector Vec is the number of its distinct entries. The scope Sp(Vec) is the
     difference between its maximum and minimum values“. Der Survey formalisiert 197 also mit der *Anzahl* der
     verschiedenen Werte. Unsere Lesart (max − min, also Sp in der Notation des Surveys) folgt Roucairol & Cazenave
     und dem Wortlaut „range“ in WoW. Das bleibt eine **dokumentierte Interpretationsentscheidung**.
   - S. 2319: Der Survey definiert die Gravity-Matrix als „Gr_uv = (d(u) · d(v) · d(u, v))“, ohne Faktor 1/(n−1) und
     *mal* statt *geteilt durch* d(u,v). Das weicht von WoW S. 52 ab. Wir folgen WoW, wie es auch das Erratum von
     Roucairol & Cazenave tut.
6. **Zählt v selbst zu E(v)?** (gefunden in Phase 1 am 2026-12-19) WoW Nr. 96 und der Survey sagen nur „number of
   vertices at even distance“. Distanz 0 ist gerade, dann gehört v dazu („inklusiv“). Der Code von Roucairol &
   Cazenave zählt v **nicht** mit: `even_vec` in `refutationGBR/src/models/conjectures/invariants.rs` prüft
   `if vert != vert2`. Das hat Folgen:
   - Inklusiv gilt für **jeden geraden Kreis ΣD = ΣE**, die Voraussetzung ist also erfüllt. **C₁₆ verletzt dann beide
     Eigenwert-Lesarten**, mit exakt zertifizierter Marge [−0.0598225570860656 ± 2.5e-17]. Damit ist C₁₆ unter der
     inklusiven Konvention der kleinste Kreis, der ein Gegenbeispiel ist.
   - Exklusiv ist ΣE = 112 < ΣD = 128, C₁₆ fällt also aus der Voraussetzung. Dann ist C₁₇ der kleinste Kreis, wie
     publiziert.
   - Für die inklusive Lesart spricht: WoW 322 („Inverse Even“ = Σ 1/Ev(v)) wäre sonst für K₂ eine Division durch
     null.
   - In den gelesenen Quellen wird C₁₆ nicht erwähnt. 197 ist ohnehin schon widerlegt, wir beanspruchen also
     **keine neue Widerlegung**, sondern nur einen konventionsabhängigen kleineren Kreis.

**Unsere normierte Form (umgesetzt in `conjectures/graffiti_197.py`):**
- `margin(G) = (max spec Gr − min spec Gr) + λ(A)`, wobei λ je nach Lesart der zweitkleinste Adjazenz-Eigenwert
  *mit* Vielfachheit (`mult`) oder der zweitkleinste *verschiedene* (`distinct`) ist.
- Gemeinsame Voraussetzungen: zusammenhängend, n ≥ 2. Pro Lesart kommt ΣD ≤ ΣE dazu, mit E(v) ohne v (`excl`) bzw.
  mit v (`incl`).
- Daraus ergeben sich **vier Lesarten**: `mult_excl` (primär, reproduziert Roucairol & Cazenave), `distinct_excl`,
  `mult_incl` und `distinct_incl`.
- Gr hat rationale Einträge. Mit dem Hauptnenner multipliziert ergibt sich eine ganzzahlige Matrix, also ist auch
  hier ein exaktes charakteristisches Polynom über ℤ möglich.

### Nachrechnung (Phase 0, Wegwerf-Rechnung)
Die Rechnung war ein einzelner stdlib-Ausdruck im Scratchpad und ist **kein Projektcode**. Sie nutzt die analytische
Zirkulanten-Formel, ist also nur float und noch nicht exakt verifiziert.

| Graph | ΣD ≤ ΣE? | λ_{n−1} (mit Vielf.) | 2. versch. EW | range(Gr) | margin (mit Vielf.) | margin (verschieden) |
|---|---|---|---|---|---|---|
| C₁₃ | ja | −1.9419 | −1.4970 | 2.0910 | +0.149 | +0.594 |
| C₁₅ | **nein** | −1.9563 | −1.6180 | 1.8743 | −0.082 (ungültig) | +0.256 |
| C₁₆ | nur inkl. | −1.8478 | −1.8478 | 1.7879 | −0.060 | −0.060 |
| **C₁₇** | ja | −1.9659 | −1.7004 | **1.7035** | **−0.262** | +0.003 |
| **C₂₁** | ja | −1.9777 | −1.8019 | 1.4478 | **−0.530** | **−0.354** |
| C₂₅ | ja | −1.9842 | −1.8596 | 1.2648 | −0.719 | −0.595 |

Die Werte des Papers (−1.9659 und 1.7035) sind reproduziert.

Die Zeile C₁₆ ist in Phase 1 dazugekommen und exakt verifiziert. Die C₁₅-Spalte „ΣD ≤ ΣE?“ gilt für beide
Konventionen.

**Benchmark-Graphen** (seit Phase 1 exakt verifiziert, gespeichert in `counterexamples/graffiti_197/`, nachprüfbar mit
`make verify`):

| Graph | `mult_excl` | `distinct_excl` | `mult_incl` | `distinct_incl` | Rolle |
|---|---|---|---|---|---|
| **C₁₇** | Gegenbeispiel | gilt | Gegenbeispiel | gilt | Demo-Fall, das publizierte Gegenbeispiel |
| **C₂₁** | Gegenbeispiel | Gegenbeispiel | Gegenbeispiel | Gegenbeispiel | in allen vier Lesarten robust |
| **C₁₆** | Voraussetzung verletzt | Voraussetzung verletzt | Gegenbeispiel | Gegenbeispiel | zeigt die Abhängigkeit von der Konvention |

**Negativfälle für die Regressionstests:** C₁₃ (Marge > 0), C₁₅ (Voraussetzung in beiden Konventionen verletzt) und
C₁₇ + C₃ (nicht zusammenhängend).

Ein zweiter Benchmark ist bewusst **nicht** aufgenommen. Die Kandidaten (Graffiti 29/30/289/301 aus 2409.18626,
Wagners AGX-Vermutung λ₁ + μ ≥ √(n−1) + 1) sind im Volltext nicht gegen WoW bzw. die Originalquelle geprüft. Gerade
197 zeigt, dass die Paper-Formulierungen nicht ungeprüft übernommen werden dürfen.

---

## 4. Verworfene Kandidaten

| Kandidat | Grund |
|---|---|
| Graffiti 284 (WOW-284, δ* ≤ −λ_min(D), Taillenweite ≥ 5) | **Widerlegt**: Petkov, arXiv 2607.27452v3 (15.12.2026), Hoffman–Singleton-Graph und induzierte Teilgraphen ab 38 Knoten (Abstract und Teile im Volltext via Subagent) |
| Elphick–Farber–Goldberg–Wocjan s⁺, s⁻ ≥ n−1 | Beweis behauptet: Liu, Tang, Zhang, arXiv 2607.18031 (nur Snippet, nicht gelesen). Zudem stark umkämpft |
| Brouwers Vermutung (Σ der k größten Laplace-EW ≤ m + k(k+1)/2) | Beweis behauptet (Kothari–Tudose 2026, nicht gelesen, unbestätigt). Geprüft bis n ≤ 10/11. Zahlreiche RL-Angriffe (Wagner-Framework). Hohe Konkurrenz, geringer Mehrwert |
| Graffiti 322, 290 | Definitionsstreit („range“ bzw. „gravity“) laut Erratum 2409.18626, Abschn. 5.2. Hohes Risiko einer Fehlformalisierung |
| Graffiti 197 | Bereits widerlegt, daher Benchmark |
| AGX: λ₁·π ≤ n−1, a·π ≥ …, λ₁ − α ≥ √(n−1) − n + 1, R + α ≤ n − 1 + √(n−1); Liu et al. M₂^m-Baumvermutungen | Laut Vito & Stefanus (arXiv 2306.07956v2, Abstract) 2023 widerlegt („refutes six open conjectures“) |
| AGX λ₁ + μ ≥ √(n−1) + 1; Favaron λ₂ ≤ Hc | Bereits widerlegt (Wagner 2021 bzw. Roucairol & Cazenave), höchstens Benchmark |
| Radenković–Gutman Rule 6 (P_n(2) hat die zweitkleinste LE, n ≥ 13) | Mit dem Hauptziel korreliert, daher kein unabhängiger Ersatz. Status nicht recherchiert |
| TxGraffiti-Vermutungen (arXiv 2409.19379) | Nicht im Volltext geprüft. Überwiegend NP-schwere Invarianten (Unabhängigkeit, Dominanz), passt nicht zu spektral/topologisch |
| Erdős-/OEIS-Probleme | Non-Goal laut CLAUDE.md |

---

## 5. Gesamt-Suchprotokoll (2026-12-19)

**Volltext gelesen:**
- arXiv 2409.18626v1 (HTML, via Subagent)
- ECAI-2025-PDF von Roucairol & Cazenave (lokal, `pdftotext`, Abschn. 5 und Tabelle 1)
- *Written on the Wall* (Juli 2004, Seitenbilder S. 40, 44, 46, 52, 62, 69–71)
- Radenković & Gutman 2007 (lokal, `pdftotext`)
- arXiv 2107.09162 (Teile, via Subagent)
- arXiv 1205.6487 (Intro, via Subagent)
- arXiv 2606.30996 (Teile, via Subagent)
- arXiv 2607.27452v3 (erste ca. 40k Zeichen, via Subagent)
- arXiv 2306.07956v2 (Abschn. IV, via Subagent)
- **Nachtrag 2026-12-19:** Trevisan et al., AML 24 (2011) 918–923, vollständig gelesen (`papers/AML3477.pdf`, per
  `pdftotext`)
- **Nachtrag 2026-12-19:** Aouchiche & Hansen, LAA 432 (2010) 2293–2322, gelesen: Tabelle 6 und die Definitionen im
  Anhang, S. 2312–2319 (`papers/1-s2.0-S0024379509003061-main.pdf`). Beide PDFs hat der Owner bereitgestellt,
  weil ScienceDirect (HTTP 403) und GERAD (kein PDF) nicht erreichbar waren.

**Nicht erreichbar:**
- ECAI-PDF über WebFetch (Binärdaten, daher lokal extrahiert)

**Websuchen:**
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
- Semantic Scholar: Zitate von DOI 10.2298/JSC0712343R (53 Treffer gesichtet)
- arXiv API: `abs:"Laplacian energy" AND abs:tree`, `abs:Graffiti`, `abs:"Radenkovic"`, absteigend nach Datum

**Nicht genutzt:** MathSciNet und zbMATH. Google Scholar „zitiert von“ ist durch Semantic Scholar ersetzt.

**Zeitaufwand Phase 0:** ca. 1,5–2 h.

---

**STOPP. Phase 1 beginnt erst nach dem OK des Owners.**
