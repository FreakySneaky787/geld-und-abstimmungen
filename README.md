# Kauft Geld Abstimmungen?

Studie für [politswiss.ch](https://politswiss.ch): Hängen Zeitungsinserate und Kampagnengeld mit dem Ausgang eidgenössischer Volksabstimmungen zusammen?

| Datei | Inhalt |
|---|---|
| [STUDIE.md](STUDIE.md) | Die Studie in verständlicher Sprache |
| `Studie_Geld_und_Abstimmungen.pdf` | Dieselbe Studie mit Rechenweg als PDF |
| [RECHENWEG.md](RECHENWEG.md) | Jeder Rechenschritt mit Beispiel |
| [ANALYSEPLAN.md](ANALYSEPLAN.md) | Fragen und Regeln, vor den Daten festgelegt |
| `code/` | Berechnung, Grafiken, unabhängige Gegenrechnung |
| `data/` | Swissvotes-Datensatz, Stand 30.11.2026 |
| `ergebnisse/`, `grafiken/` | Alle Tabellen und Bilder |

## Nachrechnen

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python code/analyse.py     # rechnet alles, schreibt ergebnisse/
python code/pruefung.py    # rechnet die wichtigsten Zahlen unabhängig nach
python code/grafiken.py    # zeichnet die Grafiken
python code/pdf.py         # optional: baut das PDF (braucht markdown und Chromium)
```

## Lizenz

| Teil | Lizenz | Bei Weiterverwendung nennen |
|---|---|---|
| Code (`code/`) | [MIT](LICENSE) | Lizenztext mitgeben |
| Texte, PDF, Tabellen und Grafiken | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.de) | Aaron Veider, politswiss.ch |
| Datensatz (`data/`) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.de) | Swissvotes, Année Politique Suisse, Universität Bern |
