# LinkedIn-Notizen (nicht posten, bevor die Checkliste erfüllt ist)

## Positionierung
Beide Seiten gleichzeitig zeigen: **SWE-Substanz** (schlanke Schnittstelle, Trennung von Suche und exaktem
Verifier, reproduzierbare Benchmarks, One-Command-Setup) **und theoretische Tiefe** (exakte Arithmetik,
zertifizierte Intervalle, ehrliche Aussagen darüber, was eine Suche beweist und was nicht).
Zielgruppe: Tech-Leads und Recruiter (Big Tech, anspruchsvolle Startups, FDE) sowie Research- und
Master-Auswahlkommissionen.

## Sprachregeln
- Immer „widerlegt“ / „Gegenbeispiel“, **nie** „bewiesen“.
- „Bis <Datum> kein publizierter Gegenbeweis gefunden“ statt „offenes Problem“.
- Heuristik-Ergebnisse als Heuristik benennen. Nie als Schranke darstellen.
- Quellen nennen (Autoren der Vermutung, Graffiti/AutoGraphiX, arXiv 2409.18626).

## Szenario A: Jackpot (verifiziertes Gegenbeispiel zu einer publizierten Vermutung)
- Vor dem Posten: **Ergebnis von den Autoren der Vermutung oder von Fachleuten gegenchecken lassen**
  (Mail mit graph6 + Verifikationsprotokoll, einige Tage Zeit zum Antworten lassen). Optional vorher eine
  arXiv-Notiz oder eine Nachricht an die Autoren.
- Hook-Idee: „<Autoren> haben <Jahr> vermutet, dass <ein Satz>. Hier ist ein Graph mit <n> Knoten, für den das
  nicht gilt, geprüft mit exakter Arithmetik.“
- Visual: GIF der Suche auf dem echten Fund + der Graph selbst.

## Szenario B: Floor (kein neuer Fund)
- Inhalt: generisches Framework, exakter Verifier, bekannte Widerlegung (z. B. Graffiti 197) zuverlässig
  reproduziert, Benchmark vollständig vs. heuristisch, naiv vs. optimiert.
- **Keine „neue Schranke“**, außer die vollständige Suche geht nachweislich über den bekannten geprüften
  Bereich hinaus (mit Quelle für den bekannten Bereich).
- Hook-Idee: „Ein Gegenbeispiel zu finden ist leicht. *Sicher* zu sein ist der schwierige Teil. Warum ich meine
  Suche (Floats, schnell) strikt von meinem Verifier (exakt, zertifiziert) trenne.“
- Visual: das 10–15-s-GIF (Graph mutiert, Margin fällt unter 0, „VERIFIED (exact)“).

## Post-Struktur (Entwurf)
1. Hook (1–2 Zeilen, ohne Fachjargon)
2. Was eine Graph-Vermutung ist, in einem Satz + konkretes Beispiel
3. Architektur in 3 Punkten (schlanke Schnittstelle, Suche ≠ Verifier, vollständig vs. heuristisch)
4. Ergebnis (A oder B), ehrlich formuliert
5. Lehre / was ich gelernt habe (z. B. warum float64 für ein Gegenbeispiel nicht reicht)
6. Link zum Repo + GIF

## Checkliste vor dem Posten
- [ ] `make verify` reproduziert jede Behauptung aus einem frischen Klon
- [ ] Quellen korrekt zitiert und im Volltext gelesen
- [ ] Keine Aussage stärker, als die vollständige Suche bzw. der Verifier hergibt
- [ ] Nur Jackpot: Bestätigung von Autoren oder Fachleuten liegt vor
