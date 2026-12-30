"""Unabhängige Gegenrechnung der wichtigsten Zahlen.

Nutzt bewusst weder analyse.py noch pandas/statsmodels, sondern nur csv und numpy.
Bricht mit Fehler ab, wenn eine Zahl nicht mit ergebnisse/ergebnisse.json übereinstimmt.
"""
import csv
import json
from pathlib import Path

import numpy as np

BASIS = Path(__file__).resolve().parent.parent
soll = json.loads((BASIS / "ergebnisse" / "ergebnisse.json").read_text(encoding="utf-8"))


def zahl(t):
    t = t.strip().replace("’", "")
    return None if t in ("", ".") else float(t)


zeilen = []
with open(BASIS / "data" / "swissvotes_dataset.csv", encoding="utf-8-sig", newline="") as f:
    for z in csv.DictReader(f, delimiter=";"):
        if int(z["datum"][-4:]) >= 2013 and z["rechtsform"] != "5" and zahl(z["volkja-proz"]) is not None:
            zeilen.append(z)

haupt = [z for z in zeilen if zahl(z["inserate-ja"]) is not None
         and zahl(z["inserate-ja"]) + zahl(z["inserate-nein"]) >= 10]


def gleich(name, ist, erwartet, tol=1e-6):
    ok = abs(ist - erwartet) <= tol
    print(f"{'ok    ' if ok else 'FEHLER'} {name}: {ist:.4f} (erwartet {erwartet:.4f})")
    if not ok:
        raise SystemExit(1)


gleich("Anzahl Vorlagen", len(haupt), soll["auswahl"]["hauptauswertung"])
gleich("Abstimmungstage", len({z["datum"] for z in haupt}), soll["auswahl"]["abstimmungstage"])

# Hauptmodell von Hand: beta = (X'X)^-1 X'y
anteil = np.array([100 * zahl(z["inserate-ja"]) / (zahl(z["inserate-ja"]) + zahl(z["inserate-nein"])) for z in haupt])
lager = np.array([zahl(z["ja-lager"]) for z in haupt])
init = np.array([float(z["rechtsform"] == "3") for z in haupt])
y = np.array([zahl(z["volkja-proz"]) for z in haupt])
tage = np.array([z["datum"] for z in haupt])
X = np.column_stack([np.ones(len(y)), anteil, lager, init])
inv = np.linalg.inv(X.T @ X)
beta = inv @ X.T @ y
rest = y - X @ beta
# Standardfehler, gruppiert nach Abstimmungstag, mit üblicher Korrektur für kleine Stichproben
fleisch = sum(np.outer(X[tage == t].T @ rest[tage == t], X[tage == t].T @ rest[tage == t]) for t in set(tage))
G, n, k = len(set(tage)), len(y), X.shape[1]
se = np.sqrt(np.diag(inv @ fleisch @ inv) * G / (G - 1) * (n - 1) / (n - k))
# Der Datensatz rundet den Inserateanteil auf zwei Stellen, hier wird er exakt gerechnet: Toleranz 0.001
gleich("Hauptmodell, je 10 Punkte", 10 * beta[1], soll["F3_haupt"]["je_10_punkte"], 1e-3)
t = 2.0180817  # 97.5-%-Punkt der t-Verteilung mit 42 Freiheitsgraden
gleich("Intervall unten", 10 * (beta[1] - t * se[1]), soll["F3_haupt"]["bereich_unten"], 1e-3)
gleich("Intervall oben", 10 * (beta[1] + t * se[1]), soll["F3_haupt"]["bereich_oben"], 1e-3)

# Zweites Verfahren für das Intervall: ganze Abstimmungstage ziehen
rng = np.random.default_rng(1)
idx = [np.flatnonzero(tage == d) for d in sorted(set(tage))]
zug = []
for _ in range(4000):
    i = np.concatenate([idx[j] for j in rng.integers(0, G, G)])
    zug.append(10 * np.linalg.lstsq(X[i], y[i], rcond=None)[0][1])
print("Info   Intervall aus Ziehungen (Bootstrap): %.2f bis %.2f" % tuple(np.percentile(zug, [2.5, 97.5])))

# Trefferquoten von Hand
ohne = [z for z in haupt if zahl(z["inserate-ja"]) != zahl(z["inserate-nein"])]
ja = lambda z: z["volk"] == "1"
gleich("Treffer Inserate", sum((zahl(z["inserate-ja"]) > zahl(z["inserate-nein"])) == ja(z) for z in ohne), soll["F2"]["Mehr Inserate"]["treffer"])
gleich("Treffer Parteienlager", sum((zahl(z["ja-lager"]) > zahl(z["nein-lager"])) == ja(z) for z in ohne), soll["F2"]["Grösseres Parteienlager"]["treffer"])
gleich("Treffer Bundesrat", sum((z["br-pos"] == "1") == ja(z) for z in ohne), soll["F2"]["Position des Bundesrats"]["treffer"])
streit = [z for z in ohne if (zahl(z["inserate-ja"]) > zahl(z["inserate-nein"])) != (z["br-pos"] == "1")]
gleich("Streitfälle", len(streit), soll["F2_streitfaelle"]["n"])
gleich("Streitfälle, Inserate gewinnen", sum((zahl(z["inserate-ja"]) > zahl(z["inserate-nein"])) == ja(z) for z in streit), soll["F2_streitfaelle"]["inserate_gewinnen"])
geld = [z for z in zeilen if (zahl(z["finanz-ja-tot"]) or 0) + (zahl(z["finanz-nein-tot"]) or 0) > 0]
gleich("Vorlagen mit Geld", len(geld), soll["geld"]["vorlagen"])
gleich("Treffer Geld", sum((zahl(z["finanz-ja-tot"]) > zahl(z["finanz-nein-tot"])) == ja(z) for z in geld), soll["geld"]["treffer"]["treffer"])
print("Alle Prüfungen bestanden.")
