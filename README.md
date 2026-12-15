# Imitation Learning: Welches Verfahren bei welcher Datenlage? – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-imitation-verfahrenswahl-demo.streamlit.app/)**

Elftes Stück der Reihe „Imitation Learning: Lernen aus Demonstrationen“ in der „Konzepte“-Linie der Website „Sebastian Hanisch – Operations Research und Machine Learning“.
Die Stücke 1 bis 10 haben je ein Verfahren oder Problem gemessen (Verhaltensklonen, Verteilungsverschiebung, DAgger, mehr Demonstrationen, verdeckte Ursachen, vielgestaltige Experten, Rückschluss aufs Ziel, Maximale Entropie, Verteilungsabgleich, ein Planungsproblem).
Dieses Stück fragt, **welches Verfahren man bei welcher Datenlage nimmt**: fünf Fragen ergeben ein Hauptverfahren und Zusätze mit Quelle, und eine **Karte der Zellen** zählt, wo die Regel stimmte und wo nicht.
Die Regel wurde aus den Zellen der Stücke 1 bis 4 abgeleitet; ihre vier Funktionen sind **seit der Messung der frischen Zellen unverändert** (die Prüfsumme in `ivw_messreihe.json` stimmt mit dem heutigen Quelltext überein). Dass die Regel vor dieser Messung schon so lautete, kann die Demo nicht belegen: Beim Bau gab es keine Versionsgeschichte. Die Zählung trennt Rückschau (beschreibt) und Vorhersage (soll prüfen).

## Warum dieses Problem

Wer aus Demonstrationen eines Experten lernt, hat mehrere Verfahren zur Wahl und meist nicht Zeit, alle zu messen. Die einzelnen Stücke geben je eine Antwort für ihre Einstellung; hier wird gefragt, ob sich daraus eine Regel für **neue** Datenlagen ergibt, und die Regel wird an Zellen gezählt, die nicht in ihre Ableitung eingingen (neue Mengen und Rutschwerte; die Datenlage-Klasse „streuen“ kannte sie schon aus den 10 % Rutschen der Rückschau).
Das Ergebnis ist **gemischt**: Für Tabelle und 1-NN trug die Regel auf frischen Zellen (alle vier Zellen: mehr Läufe des Experten statt DAgger), für die flachen Bäume mit Rutschen nicht durchweg (Karte der Zellen unten). Der Vorsprung der Regel gegen „immer mehr Demos“ beim Regret (6 gegen 5 Zellen) ist **nicht robust**: Je Menge gepaart gezählt liegt die Regel mit 4 hinter dieser festen Strategie (5); die Zählung ist also kein Erfolg der Regel.

## Modell

* **Vehikel:** das Lagerroboter-Labyrinth der Stücke 1 bis 6 (10 × 10, 22 % Regale, Rutschen 0 bis 20 % der Schritte, Horizont $T = 4(R + C)$), Experte mit Value Iteration (γ = 0,99; für den endlichen Horizont nicht exakt optimal), Regret exakt aus Zustandsverteilungen. Ein **Ausfall** ist ein Regret über 5 (eine Messkonvention der Reihe).
* **Lerner:** Tabelle, 1-NN, Entscheidungsbaum der Tiefe 3 und 5 (flach). Die Kerne (`labyrinth.py`, `experte.py`, `lerner.py`, `bewertung.py`, `dagger.py`) sind Kopien aus „Wie viele Demonstrationen reichen?“ (Stück 4); ein Test prüft, dass sie bis auf das Präfix gleich sind (übersprungen, wenn der Schwester-Ordner fehlt).
* **Verfahren je Zelle:** A = Klonen mit einem Lauf, B = Klonen mit 11 Läufen (so viele Läufe wie DAgger nach zehn Runden), C = DAgger nach zehn Runden mit einem Lauf des Lerners je Runde, D = Klonen mit 55 Läufen (nur zur Auskunft).
* **Datenlage:** fünf Fragen: streuen die Demonstrationen (Rutschen > 0)? Kann der Experte weitere Zustände beschriften? Welcher Lerner (trifft er jede Beschriftung der Demonstrationen: Tabelle und 1-NN ja, flache Bäume und andere Lerner nicht immer)? Ist das Übergangsmodell bekannt? Ist der Experte vielgestaltig? Hängt ein Merkmal im Eingang mit der Aktion zusammen?
* **Regel (seit der Messung der frischen Zellen unverändert, `ivw_rule.hauptverfahren`):** Lerner trifft jede Beschriftung: ohne Streuung Klonen mit wenigen Läufen, mit Streuung Klonen mit mehr Demonstrationen. Lerner trifft nicht: mit Streuung Lerner oder Merkmale wechseln, ohne Streuung DAgger (wenn der Experte abfragbar ist, sonst Lerner wechseln).
  Die Fragen 3 bis 5 ändern das Hauptverfahren nicht; sie liefern Zusätze mit Quelle und der Angabe „gemessen“ oder „nicht gemessen“.
* **Einstufung:** Ein Verfahren liegt „vorn“, wenn sein größter Wert über die drei Mengen unter dem kleinsten des anderen liegt, „hinten“ im umgekehrten Fall, sonst „gleichauf“ (eine Einstufung dieser Demo, kein Test).
  Ergebnis einer Zelle: C vorn vor B: DAgger; sonst B vorn vor A: mehr Demonstrationen; sonst Klonen, wenn A in keiner Menge einen Ausfall hat; sonst Lerner wechseln. Regret und Ausfälle werden getrennt eingestuft.

## Methodik

* **Rückschau** (die Regel stammt aus den Zellen der Stücke 1 bis 4, das ist keine Prüfung): Rutschen 0 % mit Tabelle, 1-NN, Baum Tiefe 3 und 5 und Rutschen 10 % mit Tabelle, 1-NN und Baum Tiefe 5, je drei Mengen zu 40 Labyrinthen (Zufalls-Seeds ab 100000, 200000, 300000, die Mengen der Stücke 3 und 4), dazu zwei Zeilen aus Stück 6 (zwei Mengen), die nicht zur Ableitung gehörten, aber vor der Regel vorlagen, und, getrennt gezählt, die sechs Zellen des Planungsproblems aus Stück 10.
* **Vorhersage 2** (frisch): Rutschen 5 und 15 % mit Tabelle, 1-NN, Baum Tiefe 3 und 5, drei neue Mengen zu 40 Labyrinthen (Zufalls-Seeds ab 400000, 500000, 600000; in keinem Labyrinth-Stück benutzt, Stück 10 nutzt 500000 und 600000 als Seed-Starts für Dispatching-Instanzen, ein anderes Problem). Neu sind Mengen, Rutschwerte und die DAgger-Läufe; die Regel liest aber nur, ob Rutschen > 0 sind, und diese Datenlage-Klasse war mit 10 % schon belegt. Klonen bei 5 % war in Stück 4 für Tabelle, 1-NN und Baum Tiefe 3 schon gemessen (bei 15 % nicht). Eine neunte Zelle (Rutschen 10 %, Baum Tiefe 3) wurde mitgemessen, weil DAgger dort in Stück 3 nicht gemessen war; sie steht in der Karte, **nicht** in der Zählung.
* **Vorhersage 1** (Stück 10, nicht unabhängig): Die Zahlen des Planungsproblems lagen beim Aufschreiben der Regel vor. Die Regel sagt dort in allen sechs Zellen DAgger.
* **Maßstab:** die Regel gegen „immer Klonen“, „immer mehr Demos“ und „immer DAgger“, mit derselben Zählung. Ein Maß ohne Ergebnis in der Quelle zählt nicht mit.
* Die Zufallsströme sind SplitMix64 (die Läufe des Experten ziehen aus Zufalls-Seed + 1 000 000, die des Lerners aus Zufalls-Seed + 2 000 000); `ivw_messung.py` hängt eine Gruppe an `ivw_messreihe.json` an und überschreibt nie.
  Die frische Gruppe trägt die Prüfsumme der Regel (`ivw_rule.regel_pruefsumme`), mit der sie gelaufen ist; `tests/test_rule.py` vergleicht sie mit dem heutigen Quelltext.
* Die Zahlen aus den Stücken 5 bis 10 stehen mit wörtlichen Zitaten in `ivw_bands.json`; `tests/test_bands.py` prüft jedes Zitat gegen die README des Schwester-Ordners (übersprungen, wenn er fehlt). Gelesen am 2026-12-14.

## Befunde (gemessen, keine Behauptungen)

| Befund | Wert | Test |
|---|---|---|
| **Rückschau**: Treffer der Regel in den Zellen, aus denen sie stammt, und zwei Zeilen aus Stück 6 (Regret, 9 Zellen) | Regel 8, immer Klonen 3, immer mehr Demos 3, immer DAgger 3. Eine Beschreibung, keine Prüfung. Die 8 hängt an der Zelle R3 (Baum Tiefe 3 ohne Rutschen: größter Wert von DAgger 39,50, kleinster von Klonen mit 11 Läufen 39,55, Unterschied 0,05); bei einer Toleranz von 0,05 im Regret wäre R3 gleichauf, und die Regel träfe 7 von 9. | `test_zaehlung_rueckschau`, `test_rueckschau_haengt_an_r3` |
| **Rückschau**, Ausfälle (8 Zellen; die Quelle nennt bei einer Zeile von Stück 6 keine) | Regel 7, immer Klonen 3, immer mehr Demos 2, immer DAgger 1 | `test_zaehlung_rueckschau` |
| **Vorhersage 2** (8 frische Zellen), Regret | Regel 6 von 8, immer Klonen 0, **immer mehr Demos 5**, immer DAgger 1 (Einstufung nach Bereichen). Die Regel liegt um eine Zelle vor „immer mehr Demos“; das ist **nicht robust**: Je Menge gepaart gezählt (ein Verfahren liegt vorn, wenn es in allen drei Mengen besser ist) Regel 4, immer Klonen 0, immer mehr Demos 5, immer DAgger 3; nach den Mittelwerten über die drei Mengen 4, 0, 4, 4. Vor „immer Klonen“ liegt die Regel in allen drei Zählweisen. | `test_zaehlung_vorhersage2`, `test_vorhersage2_haengt_an_der_einstufung` |
| **Vorhersage 2**, Ausfälle | Regel 4 von 8, immer Klonen 0, **immer mehr Demos 5**, immer DAgger 3 (Einstufung nach Bereichen). Bei den Ausfällen liegt nach dieser Einstufung eine feste Strategie vor der Regel; je Menge gepaart und nach den Mittelwerten 4, 0, 4, 4, dann liegt keine feste Strategie vor der Regel. | `test_zaehlung_vorhersage2`, `test_vorhersage2_haengt_an_der_einstufung` |
| **Fehlschläge der Regel** (Vorhersage 2) | Rutschen 5 %, Baum Tiefe 5: DAgger vorn (Regret und Ausfälle), die Regel sagte „Lerner wechseln“. Rutschen 15 %, Baum Tiefe 5: mehr Läufe vor einem Lauf, DAgger nicht klar vorn (im Mittel über die drei Mengen liegt DAgger dort unter Klonen mit 11 Läufen, 7,49 gegen 8,00, in zwei der drei Mengen darüber), Regel „Lerner wechseln“. Rutschen 5 % und 15 %, Baum Tiefe 3: Regret getroffen, bei den Ausfällen lag DAgger vorn. | `test_fehlschlaege_der_regel`, `test_vorhersage2_haengt_an_der_einstufung` |
| **Tabelle und 1-NN mit Rutschen** (sechs Zellen: Rutschen 5, 10, 15 %, beide Lerner) | In allen sechs Zellen liegt Klonen mit 11 Läufen vor Klonen mit einem Lauf (Regret und Ausfälle); DAgger liegt in keiner vor Klonen mit 11 Läufen, hinten in vier (Regret). | `test_tabelle_und_1nn_mit_rutschen` |
| **Ohne Rutschen, Tabelle und 1-NN** | Regret 0,00 bei A, B und C in allen drei Mengen: In diesen 120 Labyrinthen (drei Mengen zu 40) genügte ein Lauf des Experten. | `test_ohne_rutschen_tabelle_und_1nn` |
| **Ohne Rutschen, flache Bäume** | Baum Tiefe 5: DAgger vorn (Regret und Ausfälle). Baum Tiefe 3: DAgger vorn im Regret (größter Wert 39,50 gegen kleinster 39,55: knapp), bei den Ausfällen gleichauf (größter Wert von DAgger 22, kleinster von Klonen mit 11 Läufen 22). | `test_ohne_rutschen_flache_baeume` |
| **Mit Rutschen, flache Bäume** (sechs Zellen: Tiefe 3 und 5, Rutschen 5, 10, 15 %; Rückschau und Vorhersage) | Regret: DAgger vorn in 1, mehr Läufe vorn in 2, „kein Verfahren außerhalb der Streuung vorn“ in 3 von 6. Ausfälle: DAgger vorn in 4, mehr Läufe in 1, „kein Verfahren vorn“ in 1. Im Mittel über die drei Mengen liegt DAgger unter Klonen mit 11 Läufen im Regret in 4 von 6 Zellen und bei den Ausfällen in 6 von 6. Die Regel sagt in allen sechs „Lerner wechseln“. | `test_mit_rutschen_flache_baeume`, `test_mit_rutschen_flache_baeume_im_mittel` |
| **Planungsproblem** (Stück 10, sechs Zellen) | DAgger gegen Klonen mit sechsmal so vielen Instanzen: vorn in 0, gleichauf in 6, hinten in 0 (Pool-Bereiche aus der README von Stück 10). | `test_planungsproblem_sechs_zellen` |
| **Gegenprobe** (live in der App) | Baum Tiefe 5 ohne Rutschen und Tabelle mit Rutschen 10 %, Menge ab Zufalls-Seed 100000: Regret und Ausfälle aller vier Verfahren stimmen mit den Zahlen der Stücke 3 und 4 überein. | `test_gegenprobe_stimmt_mit_stuecken_3_und_4` |
| **Prüfsumme** | Die vier Funktionen der Regel sind seit der Messung der frischen Zellen unverändert (Prüfsumme gleich dem heutigen Quelltext). Die Reihenfolge davor ist nicht belegt. | `test_pruefsumme_der_regel_gleich_der_der_messung` |

**Was die Zählung nicht zeigt.** Die frischen Zellen sind acht, die Mengen drei je Zelle, ein Labyrinthtyp; die Einstufung ist eine feste Regel dieser Demo. Die Regel traf den Regret in sechs von acht Zellen, gegen „immer mehr Demos“ aber nur um eine Zelle vor (nach der Einstufung nach Bereichen; je Menge gepaart liegt sie mit 4 hinter 5), und bei den Ausfällen lag nach dieser Einstufung diese feste Strategie vorn. Das Ergebnis ist gemischt, kein Erfolg der Regel.
Die Fehlschläge liegen in den vier frischen Zellen mit Bäumen und Rutschen, in denen die Regel „Lerner wechseln“ sagt: Bei den Ausfällen lag dort in drei Zellen DAgger und in einer mehr Läufe vorn, beim Regret in einer DAgger und in einer mehr Läufe. Warum, ist nicht untersucht. Die vier Funktionen der Regel wurden danach **nicht** geändert (Prüfsumme).

## Zusätze der Fragen 3 bis 5 (Auskunft, nicht gezählt)

Die Zusätze der App stützen sich auf wörtliche Zitate der Stücke 5 bis 9 (`ivw_bands.json`, Zellen H1 bis H3, M1 bis M3 und Q1, Q2). Wo ein Stück gegen einen Lerner nicht gemessen hat, steht in der App „nicht gemessen“: der Rückschluss aufs Ziel, die Maximale Entropie und der Verteilungsabgleich sind nur gegen die Tabelle verglichen, und der Vergleich ist kein fairer Wettkampf, weil sie das Übergangsmodell kennen.
Der Hinweis im Eingang schadete der Tabelle (Stück 5); auf den Trainingsdemonstrationen zeigte die Trefferquote es nicht (1,0), auf frischen Demonstrationen beim Schrittzähler deutlich (0,93 → 0,65), bei der letzten Aktion nur schwach (0,93 → 0,89).

## Ehrliche Grenzen

* **Eine Aufgabe, vier Lerner, ein Experte.** Gemessen ist im Labyrinth (10 × 10, 22 % Regale, Rutschen 0 bis 20 %) und, nur für die sechs Zellen von Stück 10, im Planungsproblem. Für andere Lerner überträgt die Regel nur.
* **Experte nicht abfragbar: nicht gemessen.** Alle gerechneten Zellen setzen voraus, dass der Experte abfragbar ist (DAgger wird ja gemessen); die Empfehlung für „nicht abfragbar“ ist eine Folgerung der Regel, keine Messung.
* **Wenige Zellen, drei Mengen.** Die Zählung der frischen Zellen hat acht Zellen; „vorn“ und „gleichauf“ sind eine Einstufung nach Bereichen über drei Mengen, kein Test; die Zählung der frischen Zellen ändert sich mit der Einstufung (siehe Befunde).
* **Die Rückschau ist keine Prüfung, Vorhersage 1 ist nicht unabhängig.** Beide sind getrennt ausgewiesen. Für Vorhersage 2 belegt die Prüfsumme nur, dass die Regel seit der Messung unverändert ist, nicht die Reihenfolge davor.
* **Die Regel ist grob.** Sie liest nur drei der fünf Fragen, und der Lerner geht nur über „trifft jede Beschriftung“ ein. Bei den flachen Bäumen mit Rutschen war sie in der Hälfte der Zellen (Regret) bzw. in einer von sechs (Ausfälle) richtig.
* **Kosten:** gezählt sind Läufe des Experten, Läufe des Lerners und beschriftete Paare. Rechenzeiten und der Preis eines Etiketts sind nicht gemessen und stehen nicht in der App.
* **Das Maß „Ausfall“ (Regret über 5)** ist eine Konvention dieser Reihe, keine Größe aus der Literatur.
* **Quellenlage:** Aus der Literatur nennt die Demo nur die Worst-Case-Schranke von Ross, Gordon und Bagnell (2011); welches Verfahren bei welcher Datenlage besser ist, sagt sie nicht.

## Verifikation

* **Testsuite:** 143 Tests (`pytest tests/`): Regel (Handfälle, Eigenschaften, Prüfsumme), Einstufung gegen ein unabhängiges Orakel, Zitate gegen die README der Schwester-Ordner, Kerne gegen die Kopien der Stücke, jede Zahl dieser README (`tests/test_claims.py`), Verdikte, Presets, Layout, Fußzeile, Laufzeit-Importe und die App (AppTest).
* **Kein Linux-Lauf lokal.** Docker war beim Bau nicht verfügbar; die CI auf Linux ist noch nicht gelaufen.
* **Keine Mutationstests** (seit 2026-10-28 nicht mehr vorgesehen).

## Dateistruktur

```
imitation-verfahrenswahl-demo/
├── app.py                  # Streamlit-App: Fragen, Empfehlung, Karte der Zellen, Gegenprobe, Von Hand, Grenzen, Mathematik
├── ivw_rule.py             # die Regel (seit der Messung unverändert), Einstufung, Zusätze, Zählung
├── ivw_evaluation.py       # Zeilen der Karte, Verdikte, Gegenprobe
├── ivw_algorithm.py        # Zelle messen: Klonen mit 1, 11, 55 Läufen und DAgger in 40 Labyrinthen
├── ivw_messung.py          # Messskript: hängt eine Gruppe an ivw_messreihe.json an
├── ivw_messreihe.json      # Messung (Rückschau, frisch mit Prüfsumme der Regel)
├── ivw_bands.json          # übernommene Zahlen der Stücke mit wörtlichen Zitaten
├── ivw_constants.py, ivw_presets.py, ivw_visualization.py, ivw_layout.py, ivw_rng.py
├── labyrinth.py, experte.py, lerner.py, bewertung.py, dagger.py   # Kopien aus Stück 4
└── tests/
```

## Lokal ausführen

```bash
pip install -r requirements.txt
streamlit run app.py --server.port 9596
```

Der Port steht nur hier; die App liest ihn von außen (`--server.port`).

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly und NumPy.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
