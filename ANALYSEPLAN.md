# Analyseplan: Kauft Geld Abstimmungen?

Studie für politswiss.ch. Entwurf vom 30. Dezember 2026, geschrieben **vor** dem Öffnen des Datensatzes.

Schon bekannt waren beim Schreiben: das Codebuch, veröffentlichte Zahlen von Année Politique Suisse (APS) und einzelne Detailseiten auf Swissvotes, darunter Nr. 662, 665, 671 und 690. Der Plan ist also nicht völlig blind entstanden. Jede spätere Abweichung wird unten im Abschnitt «Änderungen» mit Datum und Grund festgehalten.

## 1. Worum es geht

Hängt der Anteil der Ja-Werbung mit dem Ja-Anteil an der Urne zusammen, auch wenn man berücksichtigt, wie stark die Parteien hinter einer Vorlage sind?

**Eigener Beitrag.** Le Temps hat laut Zusammenfassung die Budgets von 24 Vorlagen seit März 2024 verglichen [1, Volltext nicht gelesen]. Diese Studie nutzt zusätzlich die Zeitungsinserate seit 2013. APS zählte bis Juni 2026 117 erfasste Inseratekampagnen [2]. Dazu kommen Parteistärke und Rechtsform als Vergleich sowie offener Code.

## 2. Fragen

| Nr. | Frage | Rolle |
|---|---|---|
| F1 | Wie ungleich sind Inserate und Geld auf Ja und Nein verteilt? | beschreibend |
| F2 | Wie oft gewinnt die Seite mit mehr Inseraten, verglichen mit der Seite des stärkeren Parteienlagers und der Seite des Bundesrats? | beschreibend |
| **F3** | **Hängt der Anteil der Ja-Inserate mit dem Ja-Anteil zusammen, wenn Parteistärke, Bundesratsposition und Rechtsform berücksichtigt sind?** | **Hauptfrage** |
| F4 | Werden knappe Vorlagen stärker beworben? | Prüfung auf umgekehrte Wirkung |
| F5 | Passen Inserate und deklarierte Einnahmen seit 2024 noch zusammen? | Prüfung der Messgrösse |

## 3. Daten

Einzige Rechengrundlage ist der Swissvotes-Datensatz (Stand 30.11.2026, CC BY 4.0) [3]. Variablen gemäss Codebuch [4]:

| Zweck | Variablen |
|---|---|
| Resultat | `volkja-proz`, `annahme` |
| Inserate, ab 2013 | `inserate-total`, `inserate-je-ausgabe`, `inserate-ja`, `inserate-nein`, `inserate-jaanteil` |
| Deklarierte Einnahmen, ab 2024 | `finanz-ja-tot`, `finanz-nein-tot` |
| Vergleichsgrössen | `ja-lager`, `nein-lager`, `br-pos`, `rechtsform` |
| Gruppierung | `datum`, `anr` |

**Auswahl**
- Vorlagen ab 2013 mit erfassten Inseraten.
- Ohne Stichfragen (`rechtsform` = 5), weil es dort kein Ja und Nein gibt.
- Hauptauswertung nur mit mindestens 10 Inseraten, die klar Ja oder Nein werben. Bei weniger springt der Anteil schon wegen eines einzigen Inserats stark.
- Fehlende Werte werden nicht geschätzt. Jede ausgeschlossene Vorlage wird mit Grund aufgelistet. Bei Nr. 690 (29.11.2026) zeigte Swissvotes am 30.12.2026 noch keine Inserate- und Finanzzahlen.

## 4. Rechenschritte

**F1.** Verteilung von `inserate-jaanteil` und des Ja-Anteils an den deklarierten Einnahmen (`finanz-ja-tot` geteilt durch die Summe beider Lager).

**F2.** Drei Trefferquoten auf denselben Vorlagen, je mit 95-%-Wilson-Intervall: mehr Inserate, grösseres Parteienlager, Position des Bundesrats. Gleichstände werden ausgewiesen und nicht gezählt. «Gewinnen» heisst hier Volksmehr. Fälle, die am Ständemehr scheitern, werden separat genannt.

**F3, Hauptmodell.** Lineare Regression:

`volkja-proz ~ inserate-jaanteil + ja-lager + br-pos + Volksinitiative (ja/nein)`

- Ausgewiesen wird die Veränderung des Ja-Anteils je 10 Prozentpunkte mehr Ja-Inserate, mit 95-%-Intervall.
- Standardfehler nach Abstimmungstag gruppiert, weil Vorlagen vom selben Tag nicht unabhängig sind.
- Vergleich der Vorhersagefehler mit und ohne Inserate. Dabei wird jeder Abstimmungstag einmal weggelassen und vorhergesagt.
- `br-pos` und Volksinitiative dürften stark zusammenhängen. Das wird geprüft und ausgewiesen.

**F4.** Rangkorrelation (Spearman) zwischen `inserate-je-ausgabe` und dem Abstand des Ja-Anteils zu 50 %. Einschränkung: Kampagnen reagieren auf die *erwartete* Knappheit. Im Datensatz steht nur die tatsächliche.

**F5.** Rangkorrelation zwischen Ja-Anteil der Inserate und Ja-Anteil der Einnahmen. Wegen der kleinen Fallzahl nur beschreibend.

**Robustheit zu F3**, alle Ergebnisse werden gezeigt, auch die unpassenden:
1. Schwelle 1 und 30 statt 10 Inserate
2. nur Volksinitiativen
3. 2013–2019 und ab 2020 getrennt
4. nur Vorlagen mit 45 bis 55 % Ja (Achtung: Auswahl nach dem Resultat, daher nur ergänzend)
5. ohne die einflussreichsten Einzelfälle

## 5. Wie Ergebnisse gelesen werden (vorher festgelegt)

| Ergebnis F3 | Formulierung |
|---|---|
| Intervall ganz über 0 | «Mehr Ja-Werbung geht mit mehr Ja-Stimmen einher.» Nicht: «Werbung bewirkt …» |
| Intervall enthält 0 | «Kein klarer Zusammenhang nachweisbar.» Nicht: «Geld wirkt nicht.» |
| Intervall ganz unter 0 | «Mehr Ja-Werbung geht mit weniger Ja-Stimmen einher.» Mögliche Gründe werden diskutiert, etwa Geldeinsatz bei drohender Niederlage. |

## 6. Grenzen

- **Korrelation ist nicht Ursache.** Wer eine Niederlage befürchtet, wirbt vielleicht mehr. Wer gute Chancen sieht, sammelt vielleicht leichter Geld.
- **Inserate sind nicht die ganze Kampagne.** Plakate, Online-Werbung und Versände fehlen. APS stellt seit 2020 einen deutlich abnehmenden Trend bei den Inseraten fest und vermutet 2026 eine Verlagerung auf andere Kanäle [2].
- **Deklarierte Einnahmen sind unvollständig.** Offengelegt werden muss erst ab 50 000 Franken Aufwand [5]. Die Angaben stammen von den Kampagnen selbst [4].
- **Wenige Fälle** bei den Finanzdaten (APS nennt im Juni 2026 23 Vorlagen mit ausgewiesenen Budgets [2]).
- **Kein Rückschluss auf einzelne Stimmende.** Die Daten beschreiben Vorlagen, nicht Personen.

## 7. Gegenargumente, die in den Text gehören

- *Geld wirkt doch:* Jaquet, Sciarini und Gava finden bei 323 Vorlagen einen Effekt für beide Seiten [6, nur Zusammenfassung gelesen]. Zumofen findet ihn vor allem bei knappen Vorlagen [7, nur Zusammenfassung gelesen].
- *Kein Zusammenhang beweist keine Wirkungslosigkeit:* Wenn beide Seiten werben, können sich Wirkungen aufheben.
- *Geld wirkt früher:* etwa beim Sammeln von Unterschriften oder bei der Frage, welche Themen überhaupt vors Volk kommen. Das misst diese Studie nicht.

## 8. Ergebnis der Arbeit

Deutscher Text, Tabellen, Grafiken, Code und ein Rechenweg, mit dem sich jede Zahl nachprüfen lässt. Eine persönliche Meinung des Autors steht getrennt von den Ergebnissen, wie bei den bisherigen Studien auf politswiss.ch.

## Quellen

1. Le Temps: *In charts: does money buy happiness in politics?* <https://www.letemps.ch/en/switzerland/in-charts-does-money-buy-happiness-in-politics-a-comparison-of-campaign-budgets-in-recent-federal-votes>
2. Heidelberger/Bühlmann (2026): *APS-Zeitungs- und Inserateanalyse zu den Abstimmungen vom 14. Juni 2026*, Zwischenstand 4.6.2026. <https://swissvotes.ch/attachments/5c92d3d2c9c0fa13d478622d0be53e255b6203c2536eb8462124b5725d04476c>
3. Swissvotes: Datensatz. <https://swissvotes.ch/page/dataset>
4. Swissvotes (2025): Codebuch. <https://swissvotes.ch/page/dataset/codebook-de.pdf>
5. SRF, 28.8.2026. <https://www.srf.ch/news/schweiz/urnengang-vom-27-september-fast-acht-millionen-franken-fuer-den-abstimmungskampf-budgetiert>
6. Jaquet/Sciarini/Gava: *Can't buy me votes?*, West European Politics. <https://archive-ouverte.unige.ch/unige:148423>
7. Zumofen (2016). <https://www.anneepolitique.swiss/static_files/2016_zumofen.pdf>

## Änderungen

**30. Dezember 2026, nach der Datenprüfung, aber vor der ersten Berechnung eines Zusammenhangs:**

1. **`br-pos` fällt aus dem Hauptmodell.** Seit 2013 lehnte der Bundesrat jede der 66 Volksinitiativen ab und befürwortete jede andere Vorlage (Stichfrage ausgenommen). `br-pos` und «Volksinitiative» enthalten also dieselbe Information. Im Modell bleibt nur «Volksinitiative». Beide Einflüsse lassen sich mit diesen Daten **nicht** trennen.
2. **Gemeinsame Kampagnen.** Nr. 614/615 und 659/660 haben identische Inseratezahlen, Nr. 674/675 identische Einnahmen. Zusätzliche Robustheitsprüfung: jedes Paar zählt nur einmal (Mittelwert der Resultate). In F5 zählt das Paar 674/675 nur einmal, soweit Inserate vorliegen.
3. **F4:** `inserate-je-ausgabe` fehlt ab 2024. Zusätzlich wird deshalb mit `inserate-total` gerechnet.
4. **Ergänzung, nicht Teil des ursprünglichen Plans:** Trefferquote der Seite mit den höheren deklarierten Einnahmen seit 2024. Nur beschreibend.
5. **Finanzdaten:** Vorlagen, bei denen beide Seiten 0 Franken ausweisen (Bargeld, Nr. 682.1/682.2), haben keinen Anteil und fallen dort weg.

**30. Dezember 2026, nach der ersten Berechnung** (ändert das Hauptmodell und die Auswahl nicht):

6. Ergänzt wurden die Angabe, ab welcher Grösse ein Zusammenhang erkennbar wäre, ein Rechenbeispiel und ein Binomialtest zu den Streitfällen in F2 (nur in `ergebnisse.json`).
7. Zumofen (2016) wird in der Studie nicht zitiert. Der Volltext war nicht zugänglich, und die gefundenen Zusammenfassungen widersprechen sich. Neu aufgenommen ist Barbieri (2026).

**30. Dezember 2026, nach der Veröffentlichung** (keine Zahl ändert sich):

8. Zumofen (2016) wird nun doch zitiert (ersetzt Punkt 7). Gelesen wurden Auszüge, darunter der Abschnitt zu den Volksabstimmungen. Ergänzt sind ausserdem der stärkere Effekt bei Herausforderern (Jaquet, Sciarini und Gava), die fehlenden Beträge ab Juni 2026 und der Hinweis, dass der Geldvergleich nachträglich dazukam.
