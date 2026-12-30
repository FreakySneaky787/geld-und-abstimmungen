# Rechenweg

Jede Zahl der Studie entsteht in `code/analyse.py` und steht in `ergebnisse/`. Hier steht, was dabei passiert.

## 1. Daten einlesen

- Datei: `data/swissvotes_dataset.csv`, heruntergeladen am 30.12.2026 von <https://swissvotes.ch/page/dataset>.
- Prüfsumme (SHA-256): `81b6291dadc75a27cb3186c14469709d7644869e5dc2b14cb9f990311786ea77`
- Beträge wie `4’144’607` werden zu Zahlen, ein Punkt `.` bedeutet «kein Wert».

## 2. Vorlagen auswählen

| Schritt | Vorlagen |
|---|---|
| Ab 2013, mit Resultat, ohne Stichfrage | 128 |
| davon mit Inseratedaten | 118 |
| davon mit mindestens 10 klaren Ja- oder Nein-Inseraten | **114** |

## 3. Anteil der Ja-Inserate

Ja-Inserate geteilt durch Ja- plus Nein-Inserate. Neutrale Inserate zählen nicht.

**Beispiel [Biodiversitätsinitiative](https://politswiss.ch/abstimmungen/biodiversitaetsinitiative-2024/)** ([Daten bei Swissvotes](https://swissvotes.ch/vote/671.00)): 184 Ja, 150 Nein. 184 ÷ (184 + 150) = **55,09 %**

## 4. Trefferquoten

Für jede Vorlage: Hat die Seite gewonnen, die mehr Inserate hatte (das grössere Parteienlager, den Bundesrat)? Treffer geteilt durch alle Fälle.

**Beispiel:** Bei der [Biodiversitätsinitiative](https://politswiss.ch/abstimmungen/biodiversitaetsinitiative-2024/) gab es mehr Ja-Inserate, das Volk sagte Nein. Kein Treffer für die Regel «mehr Inserate». Der Bundesrat war dagegen: Treffer für die Regel «Bundesrat».

74 Treffer ÷ 112 Fälle = 66,1 %. Der Unsicherheitsbereich folgt der Methode von Wilson.

## 5. Hauptmodell

Die lineare Regression sucht die Formel, die alle 114 Resultate zusammen am besten trifft:

> Ja-Anteil = 29,86 − 0,0557 × Anteil Ja-Inserate + 0,5103 × Wählendenanteil Ja-Lager − 5,67 (nur bei Volksinitiativen)

**Beispiel [Biodiversitätsinitiative](https://politswiss.ch/abstimmungen/biodiversitaetsinitiative-2024/)** (55,09 % Ja-Inserate, Ja-Lager 38,36 %):

| Teil | Rechnung | Wert |
|---|---|---|
| Grundwert | | 29,86 |
| Inserate | −0,0557 × 55,09 | −3,07 |
| Parteien | 0,5103 × 38,36 | +19,57 |
| Volksinitiative | | −5,67 |
| **Modellwert** | | **40,69** |
| Tatsächlich | | 36,96 |

Das Modell liegt hier 3,7 Punkte daneben. Es erklärt rund 55 % der Unterschiede zwischen den Vorlagen (R² = 0,55).

**Umrechnung für den Text:** −0,0557 je Prozentpunkt × 10 = **−0,56 je 10 Punkte**.

**Unsicherheitsbereich:** Vorlagen vom selben Tag sind nicht unabhängig voneinander. Deshalb wird die Unsicherheit nach Abstimmungstag gruppiert (43 Gruppen). Das ergibt −1,56 bis +0,45. Ein zweites Verfahren, das zufällig ganze Abstimmungstage zieht, ergibt −1,46 bis +0,47.

**Was hätte man entdecken können?** Ein Zusammenhang von etwa 1,4 Punkten je 10 Punkte Ja-Inserate wäre mit rund 80 % Wahrscheinlichkeit aufgefallen. Kleinere übersieht die Studie leicht.

## 6. Vorhersagetest

Jeder Abstimmungstag wird einmal weggelassen, das Modell neu gerechnet und der weggelassene Tag vorhergesagt.

| Das Modell kennt | Mittlerer Fehler |
|---|---|
| nur den Durchschnitt | 13,0 Punkte |
| nur die Inserate | 11,6 Punkte |
| Parteistärke und Rechtsform | 8,2 Punkte |
| Parteistärke, Rechtsform und Inserate | 8,2 Punkte |

## 7. Gegenproben

| Auswahl | Je 10 Punkte Ja-Inserate | Bereich (95 %) | Vorlagen |
|---|---|---|---|
| Hauptmodell | −0,56 | −1,56 bis +0,45 | 114 |
| Mindestens 1 Inserat | −0,49 | −1,50 bis +0,52 | 117 |
| Mindestens 30 Inserate | −0,49 | −1,44 bis +0,46 | 102 |
| Nur Volksinitiativen | −0,48 | −2,13 bis +1,18 | 55 |
| Nur Behördenvorlagen | −0,63 | −1,85 bis +0,59 | 59 |
| Nur 2013 bis 2019 | −0,43 | −1,79 bis +0,93 | 61 |
| Nur ab 2020 | −0,32 | −1,42 bis +0,78 | 53 |
| Nur knappe (45 bis 55 % Ja) | −0,54 | −1,06 bis −0,03 | 24 |
| Ohne einflussreiche Einzelfälle | −0,45 | −1,16 bis +0,26 | 104 |
| Gemeinsame Kampagnen einmal | −0,55 | −1,56 bis +0,46 | 112 |

## 8. Unabhängige Gegenrechnung

`code/pruefung.py` rechnet die wichtigsten Zahlen ein zweites Mal, ohne den Code und die Statistikpakete der Hauptrechnung. Stimmt etwas nicht überein, bricht es mit einer Fehlermeldung ab. Stand 30.12.2026: alle Prüfungen bestanden.
