# graph-conjecture-hunter

Ein allgemeiner **Gegenbeispiel-Sucher** für *publizierte* Vermutungen über Graph-Invarianten.
Abgedeckt sind spektrale Invarianten (Adjazenz-/Laplace-Eigenwerte, Energie, …) und topologische Indizes
(Randić, Wiener, Zagreb, …). **Ziel ist Widerlegung, kein Beweis.** Ein Fund zählt erst, wenn ein exakter
Verifier, der von der Suche unabhängig ist, ihn bestätigt hat.

Zeitbudget: **6–12 h** bis zum vorzeigbaren MVP. Der Owner ist Informatik-Student. Das Projekt soll zwei Dinge
zeigen: starkes Software Engineering (saubere Architektur, Tests, Reproduzierbarkeit) und theoretische Tiefe
(exakte Arithmetik, ehrliche Aussagen).

---

## Harte Regeln (gelten in jeder Phase)

1. **Ehrlichkeit bei Aussagen**
   - Nur eine vollständige Suche (nauty `geng` über alle nicht-isomorphen Graphen einer Klasse) erlaubt Aussagen
     der Form „kein Gegenbeispiel bis n = N“.
   - Heuristik-Ergebnisse werden **nie** als Schranke ausgegeben. Höchstens: „Heuristik fand nichts
     (X Auswertungen, Seed S)“.
   - Immer „widerlegt“ / „Gegenbeispiel“ schreiben, nie „bewiesen“.
   - Status einer Vermutung: „bis <Datum> kein publizierter Gegenbeweis gefunden“, mit Suchprotokoll.
     Nie „offen“ ohne diesen Zusatz schreiben.
2. **Nur publizierte Vermutungen.** Keine selbst generierten, unpublizierten oder von einem LLM erfundenen.
3. **Volltext statt Snippets.** Status-Annahmen nur aus tatsächlich gelesenem Quelltext (arXiv-HTML/PDF,
   Journal). Suchsnippets und Zusammenfassungen sind Hinweise, keine Belege.
4. **verify/ teilt keinen Code mit search/.** Auch keine Hilfsfunktionen und keinen graph6-Parser.
5. **Stop-Gate nach Phase 0** (siehe unten).
6. Commits nur, wenn der Owner darum bittet. Commit-Messages enden mit:
   `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`

---

## Gewählte Ziele (Phase 0 abgeschlossen, vom Owner freigegeben am 2026-12-19)

Details, wörtliche Quellen und Suchprotokoll: `TARGETS.md`.

- **Hauptziel:** Radenković–Gutman (J. Serb. Chem. Soc. 72 (2007), „Rule 2“): Für jeden Baum T mit n Knoten gilt
  LE(P_n) ≤ LE(T), mit LE = Σ|μ_i − 2m/n| über die Laplace-Eigenwerte. `margin(T) = LE(T) − LE(P_n)`.
  Graphklasse: **Bäume**. Gesicherte vollständig geprüfte Schranke aus der Literatur: **n ≤ 18** (Trevisan et al.
  2011, Volltext gelesen am 2026-12-19). Neu ist also erst n ≥ 19.
- **Ersatz:** Graffiti 195 (nur nach Rücksprache).
- **Benchmark und Demo:** Graffiti 197 in der Fassung aus *Written on the Wall*:
  −λ_{n−1}(A) ≤ max spec Gr − min spec Gr, für zusammenhängende Graphen mit ΣD ≤ ΣE. Es gibt vier Lesarten:
  „2-nd smallest“ mit oder ohne Vielfachheit (`mult`/`distinct`), kombiniert mit E(v) ohne oder mit v selbst
  (`excl`/`incl`). Primär ist `mult_excl`, das ist die Lesart von Roucairol & Cazenave.
  - Gegenbeispiele: C₁₇ (beide `mult`-Lesarten), C₂₁ (alle vier Lesarten) und C₁₆ (nur `incl`).
  - Negativfälle: C₁₃, C₁₅ und C₁₇ + C₃. Details in TARGETS.md, Abschn. 3.
- **`papers/`** (gitignored): vom Owner abgelegte Volltext-PDFs. Trevisan et al. 2011 und Aouchiche & Hansen 2010
  wurden am 2026-12-19 gelesen und in `TARGETS.md` eingearbeitet. Neue PDFs werden genauso behandelt.

---

## Architektur

- **Schlanke Schnittstelle:** eine Vermutung = eine Datei (Invariante(n), Ungleichung, Voraussetzungen,
  Quelle). Implementiert werden **nur** das Hauptziel und der Benchmark-Fall. Kein Plugin-System, keine weiteren
  Vermutungen auf Vorrat.
- **Getrennte Module:** `search/` (schnell, float64 erlaubt), `verify/` (exakt), `viz/`, `bench/`,
  `conjectures/`, `counterexamples/`.

```
graph-conjecture-hunter/
├── conjectures/      # genau 2 Dateien: Hauptziel + Benchmark-Fall
├── search/           # schnell, float64 erlaubt (numpy); vollständig (geng) + heuristisch
├── verify/           # exakt; Integer/Rational/zertifizierte Intervalle; eigener graph6-Parser
├── viz/              # Live-Animation + GIF-Export
├── bench/            # reproduzierbare Benchmarks
├── counterexamples/  # bestätigte Funde: <conj-id>/<hash>.g6 + verification.json/.md
├── tests/            # Regressionstests (bekannte Widerlegungen müssen gefunden und bestätigt werden)
├── TARGETS.md        # Ergebnis von Phase 0
└── Makefile          # make demo / make verify / make bench / make test
```

### Vermutungsdatei (z. B. `conjectures/graffiti_197.py`)
Jede Datei legt nur fest, *was* gilt, nicht *wie* es berechnet wird:
- `id`, `title`, Erklärung in einem Satz in Alltagssprache
- `invariants`: Verweise auf benannte Invarianten aus einer Registry (z. B. `lambda1`, `randic`, `wiener`,
  `m1`, `diameter`)
- `inequality`: linke Seite, Relation (`<=`, `<`, `>=`, …), rechte Seite, als Ausdruck über den Invarianten
  (kleine, eingeschränkte Ausdruckssprache oder Funktion über einem Invarianten-Dict; kein `eval` beliebiger
  Strings)
- `preconditions`: z. B. `connected`, `tree`, `n_min`, `not_complete`, `triangle_free`
- `source`: Zitat, Link, Seite bzw. Nummerierung in der Quelle, Prüfdatum
- `status`: `benchmark-refuted` (mit bekanntem Gegenbeispiel als graph6) oder `target`
- Konvention für `margin`: `margin(G) = RHS − LHS`, so normiert, dass **margin < 0 ⇔ Verletzung**

Suche, Verifier und Visualisierung arbeiten über diese Datei und die Invarianten-Registry, ohne die Vermutung
hart zu verdrahten. Die Invarianten-Registry enthält nur die Invarianten, die Hauptziel und Benchmark brauchen.

**Zwei Invarianten-Registries:** `search/invariants.py` (float64/numpy, schnell) und `verify/invariants.py`
(exakt), unabhängig voneinander implementiert. Tests vergleichen beide auf Zufallsgraphen, damit Abweichungen
früh auffallen.

---

## Phase 0: Ziel-Auswahl (**harte Timebox 2 h**) → `TARGETS.md`, danach **STOPP**

Suchbereich: publizierte Vermutungen über Graph-Invarianten, spektral oder topologische Indizes. Typische
Quellen: AutoGraphiX-Papers (Aouchiche, Hansen, Caporossi), Graffiti / Graffiti.pc / TxGraffiti, Papers in
*MATCH Communications in Mathematical and in Computer Chemistry*, *Linear Algebra and its Applications*,
*Discrete Applied Mathematics* sowie Surveys zum Randić-, Zagreb- und Wiener-Index.

Lieferung `TARGETS.md`:
1. **Breit sichten, dann eng entscheiden: GENAU 1 Hauptziel + 1 notierter Ersatzkandidat**, beide ohne bekannten
   Gegenbeweis. Den Ersatzkandidaten nur verwenden, wenn sich das Hauptziel noch in Phase 0 als widerlegt oder
   ungeeignet herausstellt. Kurze Begründung der Wahl. Bevorzugt Vermutungen, die sich in einem Satz erklären
   lassen. Pro Vermutung (Hauptziel und Ersatz):
   - exakte Ungleichung (wörtlich aus der Quelle übernommen, dazu unsere normierte Margin-Form)
   - Voraussetzungen (zusammenhängend? Baum? n ≥ ?)
   - Quelle mit Link + Fundstelle im Text
   - bekannter vollständig geprüfter Bereich (falls in der Quelle oder in Folgearbeiten genannt)
   - Einschätzung, ab welchem n eine Suche sinnvoll ist, und warum
   - **Suchprotokoll**: welche Queries (Google Scholar, arXiv, MathSciNet/zbMATH falls erreichbar,
     „zitiert von“ der Quelle), welche Folgepapers gelesen wurden, Datum. Formulierung:
     „bis <Datum> kein publizierter Gegenbeweis gefunden“.
2. **1–2 bereits widerlegte Benchmark-Vermutungen** mit bekanntem Gegenbeispiel (Regressionstest + garantierter
   Demo-Fall). Kandidat: **Graffiti-Vermutung 197** (laut arXiv 2409.18626 dort widerlegt; **Status und exakte
   Formulierung im Volltext prüfen**). Das Gegenbeispiel muss konkret vorliegen (Graph oder reproduzierbare
   Konstruktion).
3. Verworfene Kandidaten mit einzeiliger Begründung (schon widerlegt, Suchraum zu groß, nicht erklärbar,
   unklare Quelle).

Häufige Gründe zu scheitern (aus der Vorab-Recherche, unverifiziert): Die Vermutung wurde längst in einem
Folgepaper widerlegt. Der bekannte geprüfte Bereich liegt schon jenseits dessen, was geng in vertretbarer Zeit
schafft (n ≳ 11–12 für allgemeine Graphen, bei Bäumen deutlich weiter). Die Aussage ist fehlformalisiert
(falsche Normierung, fehlende Voraussetzung).

**Nach TARGETS.md: anhalten und auf das OK des Owners warten.** Phase 1 nicht eigenständig beginnen.

---

## Phase 1: exakter Verifier + Regressionstests (müssen grün sein, bevor search/ gebaut wird)

- Eigenständige Implementierung in `verify/`, **kein gemeinsamer Code mit `search/`**, eigener graph6-Decoder
  (nur in den Tests gegen `networkx.from_graph6_bytes` geprüft, nicht zur Laufzeit).
- **Spektrale Größen**: exaktes charakteristisches Polynom über ℤ (`flint.fmpz_mat(A).charpoly()`), danach
  zertifizierte Nullstellen-Isolation mit python-flint/Arb (`fmpz_poly.complex_roots()` oder reelle Isolation;
  bei symmetrischen Matrizen sind alle Nullstellen garantiert reell; Vielfachheiten beachten). Die Verletzung
  muss **intervallarithmetisch bewiesen** sein: Das Intervall von `margin` liegt vollständig unter 0.
- **Topologische Indizes**: Wiener, Zagreb M1/M2 usw. exakt als Integer oder `fractions.Fraction`.
  Indizes mit Wurzeln (Randić `Σ 1/√(d_u d_v)`, ABC, GA, …) sind nicht rational. Sie werden daher mit Arb-Bällen
  bei steigender Präzision ausgewertet (z. B. 64 → 256 → 1024 → 4096 Bit). Ist das Vorzeichen bei 4096 Bit noch
  nicht entschieden → Status `UNDECIDED`, **nie** Gegenbeispiel. (Optional später: exakter Gleichheitstest über
  algebraische Zahlen.)
- Voraussetzungen explizit und exakt prüfen (Zusammenhang, Baum, n, …).
- Ausgabe eines bestätigten Funds: `counterexamples/<conj-id>/<hash>.g6` + `verification.json`
  (Invariantenwerte als exakte Objekte bzw. Intervalle, Präzision, Margin-Intervall, Voraussetzungen,
  Software-Versionen, Zeitstempel) + kurze `verification.md`. Mit einem Befehl nachprüfbar:
  `make verify` oder `python -m verify counterexamples/<conj-id>/<hash>.g6 --conjecture <conj-id>`.
- Regressionstests (pytest): Das Benchmark-Gegenbeispiel wird bestätigt, bekannte Nicht-Gegenbeispiele werden
  abgelehnt, Float- und exakte Registry stimmen auf Zufallsgraphen überein (innerhalb einer Toleranz).

## Phase 2: Suche

- **Kern für das Hauptziel: vollständige Baum-Aufzählung** mit nauty `gentreeg`, gestreamt per Pipe, Auswertung in
  float64 und gebündelt (Batch-Eigenwerte). Zuerst n ≤ 18 als Abgleich mit der Literatur, dann **n = 19…24**
  (rund 0,32 Mio. bis 39 Mio. Bäume). Kandidaten mit `margin < ε` gehen an den Verifier. Pro n werden die Anzahl
  der Bäume (Abgleich mit OEIS A000055), die Laufzeit und die kleinste gefundene Marge mit dem zugehörigen Baum
  protokolliert.
- Für den Benchmark Graffiti 197: `geng -c` für kleine n.
- **Heuristik (beim Hauptziel zweitrangig)** für größere n: Simulated Annealing / Tabu über Edge-Flips (Kante hinzufügen, entfernen,
  tauschen, unter Einhaltung der Voraussetzungen wie Zusammenhang), Zielfunktion = margin, Seed wird
  protokolliert. Optional: Restarts, Population.
- Jeder Kandidat läuft durch `verify/`. Nur verifizierte Funde landen in `counterexamples/`.
- **Ehrlichkeitsregel**: Nur die vollständige Suche darf „kein Gegenbeispiel bis n = N“ schreiben
  (mit Graphklasse, Anzahl geprüfter Graphen und Laufzeit). Heuristik-Ergebnisse nie als Schranke.

**FOKUS-REGEL:** Ab Phase 1 wird ausschließlich am Hauptziel gearbeitet (plus Benchmark-Fall als
Regressionstest und Demo). Zum Ersatzkandidaten wird nur nach Rücksprache mit dem Owner gewechselt.

## Phase 3: Live-Visualisierung

- 10–15 s: Der Graph mutiert (heuristische Suche auf der Benchmark-Vermutung), die Margin wird live als Kurve
  und Zahl angezeigt und läuft gegen 0, beim Bruch schlägt die Farbe um, danach exakte Verifikation und das
  Overlay **„VERIFIED (exact)“**.
- Export als GIF (matplotlib-Animation + Pillow o. ä.) für README und LinkedIn. Demo-Fall: **Benchmark
  Graffiti 197** (Ziel C₁₇ bzw. C₂₁), auch nach dem Zielwechsel. Das Hauptziel wird nicht animiert. Fester Seed,
  damit das GIF reproduzierbar ist.

## Phase 4: Benchmark + Setup

- **Primär: Durchsatz der vollständigen Baum-Suche (Hauptziel)**, naiv vs. optimiert, gemessen in Bäumen/s.
  Beispiele: Einzel-Eigenwerte vs. gebündeltes `eigvalsh`, Parsen von graph6 in Python vs. vektorisiert,
  Parallelisierung über `gentreeg res/mod`. Daraus eine Hochrechnung der Laufzeit für n = 19…24 (Basis: OEIS
  A000055).
- Sekundär (Benchmark Graffiti 197): vollständig vs. heuristisch, gemessen als Zeit bzw. Anzahl Auswertungen bis
  zum bekannten Gegenbeispiel.
- Reproduzierbar über `make bench` mit festen Seeds, Ergebnisse als Markdown-Tabelle.
- One-Command-Setup: `make setup`, `make test`, `make verify`, `make demo`, `make bench`.

**Priorität bei Zeitknappheit: Phase 1 > 2 > 3 > 4.**

## Non-Goals
Keine Beweise. Kein großes ML-Training. Keine Web-App. Keine unpublizierten Vermutungen. Keine Erdős- oder
OEIS-Probleme (dort 2025/26 stark von AI-Labs und LLM-Pipelines umkämpft).

---

## Umgebung (Stand 2026-12-19)
- Linux (Arch-basierter Kernel), Python **3.14** als System-Python. `python-flint` und `nauty` sind
  **nicht installiert**.
- `uv` ist **nicht** installiert (geprüft 2026-12-19), System-numpy ebenfalls nicht.
- Vorschlag: Projekt-venv über `python -m venv .venv` (oder `uv`, falls der Owner es installiert). Falls python-flint kein Wheel für 3.14 hat,
  auf 3.12/3.13 über `uv python install` ausweichen.
- nauty: Systempaket (`nauty` in Arch/extra; das Binary heißt evtl. `geng` oder `nauty-geng`), daher im
  Makefile erkennen. Installation nur nach Rückfrage beim Owner (Systempaket → sudo).
- Abhängigkeiten: `numpy`, `networkx` (nur Tests/Viz), `python-flint`, `matplotlib`, `pillow`, `pytest`.

---

## Quellen aus der Vorab-Recherche
**Alle Quellen: noch nicht im Volltext verifiziert.** Sie stammen aus Suchsnippets einer früheren Session.
Vor der Nutzung jeder Aussage daraus den Volltext lesen (Regel 3).

Direkt relevant:
- **Refutation of Spectral Graph Theory Conjectures with Search Algorithms**, arXiv 2409.18626:
  https://arxiv.org/abs/2409.18626 (PDF: https://arxiv.org/pdf/2409.18626)
  Snippet-Aussage: Suchalgorithmen widerlegen 12 bereits widerlegte Graffiti-Vermutungen „in Sekunden“ und
  außerdem die bis dahin offene **Graffiti-Vermutung 197**. Spielartige Suche, die Gegenbeispiele Kante für Kante
  aufbaut. Zitiert einen Survey von Aouchiche & Hansen (spektrale AutoGraphiX-Vermutungen) → vermutlich eine
  gute Kandidatenliste.
- **Automated conjecturing in mathematics with TxGraffiti**, arXiv 2409.19379:
  https://arxiv.org/abs/2409.19379 (HTML: https://arxiv.org/html/2409.19379v1)
  Graffiti-Nachfolger; erzeugt Ungleichungs-Vermutungen zwischen Graph-Invarianten; interaktive Website.
- Cazenave et al., Conjecture Refutation mit Suche (ECAI 2025, PDF):
  https://www.lamsade.dauphine.fr/~cazenave/papers/ConjectureRefutationECAI2025.pdf
  (Inhalt nicht geprüft; vermutlich verwandt mit 2409.18626)
- CEUR-WS Vol-4323, Paper 32: https://ceur-ws.org/Vol-4323/paper32.pdf (tauchte in der Graffiti-Suche auf,
  Inhalt unbekannt, prüfen)
- Aouchiche & Hansen, Survey zu AutoGraphiX-/spektralen Vermutungen (in 2409.18626 zitiert; genaue Referenz
  von dort übernehmen).
- Graffiti.pc (DeLaViña): https://mathworld.wolfram.com/Graffitipc.html
- Aus Vorwissen, nicht in der Suche gefunden: A. Z. Wagner, „Constructions in combinatorics via neural
  networks“ (2021, arXiv 2104.14516): Widerlegung von Graph-Vermutungen mit RL/Cross-Entropy, ein Klassiker
  als Related Work für die README.

Kontext (warum nicht Erdős/OEIS; kein Ziel):
- Quanta (Aug. 2026), AI und Erdős-Probleme: https://www.quantamagazine.org/how-ai-tore-through-a-mathematical-community-20260803/
- Science News, AI und das Erdős-Unit-Distance-Problem: https://www.sciencenews.org/article/ai-guardrails-erdos-math-problem
- OEIS Open, LLMs gegen 492 formalisierte OEIS-Vermutungen, arXiv 2608.11941: https://arxiv.org/pdf/2608.11941
- SeqFan-Thread zum Risiko der Fehlformalisierung (ein „Gegenbeispiel“ mit nicht positivem Wert war ungültig):
  https://groups.google.com/g/seqfan/c/gbb7MKvandc → **Lehre für uns: Voraussetzungen und Normierung exakt prüfen.**
- Epoch AI, FrontierMath Erdős (rechnerische Prüfung ist einseitig: ein Gegenbeispiel zu bestätigen ist leicht,
  daher ist Widerlegung das richtige Ziel): https://epoch.ai/files/frontiermath-erdos.pdf
