"""Zeichnet die vier Grafiken der Studie aus ergebnisse/. Vorher analyse.py ausführen."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

BASIS = Path(__file__).resolve().parent.parent
E = BASIS / "ergebnisse"
Z = BASIS / "grafiken"
TEXT, GRAU, RASTER = "#191919", "#666666", "#e4e4e4"
BLAU, ORANGE, AQUA, VIOLETT = "#257de0", "#f47230", "#00b894", "#6a4ce2"
QUELLE = "Daten: Swissvotes, Stand 30.11.2026 (CC BY 4.0). Eigene Berechnung."

plt.rcParams.update({
    "font.family": ["Inter", "DejaVu Sans"], "font.size": 10, "text.color": TEXT,
    "axes.edgecolor": RASTER, "axes.labelcolor": GRAU, "xtick.color": GRAU, "ytick.color": TEXT,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "axes.grid": False, "xtick.major.size": 0, "ytick.major.size": 0, "savefig.dpi": 200,
})


def fertig(fig, name, titel, unter, oben=0.86, unten=0.13, links=0.1, rechts=0.96):
    fig.subplots_adjust(top=oben, bottom=unten, left=links, right=rechts)
    h = fig.get_size_inches()[1]
    fig.text(0.02, 1 - 0.18 / h, titel, fontsize=14, fontweight="semibold", va="top")
    fig.text(0.02, 1 - 0.52 / h, unter, fontsize=10, color=GRAU, va="top")
    fig.text(0.02, 0.1 / h, QUELLE, fontsize=8, color=GRAU, va="bottom")
    fig.savefig(Z / f"{name}.png")
    fig.savefig(Z / f"{name}.svg")
    plt.close(fig)


def streuung():
    d = pd.read_csv(E / "hauptauswertung.csv", dtype={"anr": str})
    fig, ax = plt.subplots(figsize=(8, 6.6))
    ax.set_axisbelow(True)
    ax.grid(color=RASTER, lw=0.8)
    ax.axhline(50, color=GRAU, lw=1.2, ls=(0, (6, 4)))
    ax.axvline(50, color=GRAU, lw=1.2, ls=(0, (6, 4)))
    for wert, farbe, name, form in ((1, BLAU, "Volksinitiativen", "o"), (0, ORANGE, "Vorlagen der Behörden", "D")):
        t = d[d.initiative == wert]
        ax.scatter(t.ins_anteil, t.ja_volk, s=62 if form == "o" else 48, color=farbe, marker=form,
                   edgecolor="white", lw=1.2, label=f"{name} ({len(t)})", zorder=3)
    marken = {"568": ("Abzocker-Initiative", 8, 5), "571": ("Asylgesetz 2013", 8, 0), "639": ("E-ID 2021", -9, -13),
              "666": ("Renteninitiative", 0, -16), "665": ("13. AHV-Rente", 8, 3), "671": ("Biodiversität", 8, -3)}
    for nr, (text, dx, dy) in marken.items():
        r = d[d.anr == nr].iloc[0]
        ax.annotate(text, (r.ins_anteil, r.ja_volk), xytext=(dx, dy), textcoords="offset points",
                    fontsize=8.5, ha="left" if dx > 0 else "right" if dx < 0 else "center", color=TEXT)
    ax.text(1, 97, "Ja trotz mehr Nein-Werbung", fontsize=9, color=GRAU, va="top")
    ax.text(99, 3, "Nein trotz mehr Ja-Werbung", fontsize=9, color=GRAU, ha="right")
    ax.set(xlim=(-3, 103), ylim=(0, 100), xlabel="Anteil der Ja-Inserate (%)", ylabel="Ja-Anteil an der Urne (%)")
    ax.legend(loc="upper left", bbox_to_anchor=(-0.01, 1.06), ncol=2, frameon=False, handletextpad=0.3, borderaxespad=0)
    fertig(fig, "1_inserate_und_ja_anteil", "Viel Ja-Werbung, oft trotzdem ein Nein",
           "Jeder Punkt ist eine eidgenössische Vorlage, 2013 bis Juni 2026", oben=0.83, unten=0.13)


def treffer():
    d = pd.read_csv(E / "F2_trefferquoten.csv").iloc[::-1]
    fig, ax = plt.subplots(figsize=(8, 3.3))
    for i, r in enumerate(d.itertuples()):
        ax.plot([r.bereich_unten, r.bereich_oben], [i, i], color=BLAU, lw=2, solid_capstyle="round")
        ax.scatter(r.quote, i, s=90, color=BLAU, edgecolor="white", lw=1.5, zorder=3)
        ax.annotate(f"{r.quote:.0f} %", (r.quote, i), xytext=(0, 9), textcoords="offset points", ha="center", fontweight="semibold")
    ax.axvline(50, color=GRAU, lw=1.2, ls=(0, (6, 4)))
    ax.text(50.6, 2.62, "Münzwurf 50 %", fontsize=8.5, color=GRAU, va="top")
    ax.set_yticks(range(len(d)), d["Regel"])
    ax.set(xlim=(40, 100), ylim=(-0.5, 2.7), xlabel="Anteil der Vorlagen, bei denen diese Seite gewann (%)")
    ax.xaxis.grid(True, color=RASTER, lw=0.8)
    ax.set_axisbelow(True)
    n = int(d.n.iloc[0])
    fertig(fig, "2_trefferquoten", "Parteien und Bundesrat liegen öfter richtig als die Inserate",
           f"Trefferquote bei {n} Vorlagen, Linie: 95-%-Unsicherheitsbereich", oben=0.76, unten=0.24, links=0.25)


def robust():
    d = pd.read_csv(E / "F3_robustheit.csv").iloc[::-1].reset_index(drop=True)
    roh = json.loads((E / "ergebnisse.json").read_text(encoding="utf-8"))["F3_ohne_kontrollen"]
    d.loc[len(d)] = {"Variante": "Nur Inserate, ohne Kontrollen", **{k: roh[k] for k in ("je_10_punkte", "bereich_unten", "bereich_oben", "p", "n")}}
    fig, ax = plt.subplots(figsize=(8, 5.6))
    pos = [i + (0.5 if i == len(d) - 1 else 0) for i in range(len(d))]
    for i, r in zip(pos, d.itertuples()):
        stark = r.Variante in ("Hauptmodell", "Nur Inserate, ohne Kontrollen")
        f = BLAU if stark else "#8a8a8a"
        ax.plot([r.bereich_unten, r.bereich_oben], [i, i], color=f, lw=2.4 if stark else 1.8, solid_capstyle="round")
        ax.scatter(r.je_10_punkte, i, s=90 if stark else 60, color=f, edgecolor="white", lw=1.5, zorder=3)
        if stark:
            ax.annotate(f"{r.je_10_punkte:+.1f}".replace(".", ",").replace("-", "−"), (r.je_10_punkte, i),
                        xytext=(0, 9), textcoords="offset points", ha="center", fontweight="semibold")
    ax.axvline(0, color=GRAU, lw=1.2, ls=(0, (6, 4)))
    ax.text(-0.06, pos[-1] + 0.62, "0 = kein Zusammenhang", fontsize=8.5, color=GRAU, va="center", ha="right")
    ax.set_yticks(pos, [f"{v} (n={int(n)})" for v, n in zip(d.Variante, d.n)])
    ax.xaxis.grid(True, color=RASTER, lw=0.8)
    ax.set_axisbelow(True)
    ax.set(xlim=(-2.6, 3.4), ylim=(-0.6, pos[-1] + 0.9),
           xlabel="Veränderung des Ja-Anteils je 10 Punkte mehr Ja-Inserate (Prozentpunkte)")
    fertig(fig, "3_zusammenhang", "Mit Parteistärke und Rechtsform verschwindet der Zusammenhang",
           "Schätzwert und 95-%-Unsicherheitsbereich. Grau: Prüfungen mit anderer Auswahl", oben=0.86, unten=0.15, links=0.37)


def geld():
    d = pd.read_csv(E / "geld_seit_2024.csv", dtype={"anr": str})
    kurz = {"665": "13. AHV-Rente", "666": "Renteninitiative", "667": "Prämien-Entlastung", "668": "Kostenbremse",
            "669": "Körperliche Unversehrtheit", "670": "Stromgesetz", "671": "Biodiversität", "672": "BVG-Reform",
            "673": "Autobahnausbau", "674": "Mietrecht: Untermiete*", "675": "Mietrecht: Eigenbedarf*", "676": "EFAS",
            "677": "Umweltverantwortung", "678": "Zweitliegenschaften", "679": "E-ID 2025", "680": "Service citoyen",
            "681": "Initiative für eine Zukunft", "683": "SRG-Initiative", "684": "Klimafonds", "685": "Individualbesteuerung"}
    d["max"] = d[["geld_ja", "geld_nein"]].max(axis=1)
    d["reicher_gewinnt"] = (d.geld_ja > d.geld_nein) == (d.volksmehr == 1)
    d = d.sort_values(["reicher_gewinnt", "max"]).reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(8, 8.4))
    luecke = (~d.reicher_gewinnt).sum()
    pos = [i + (1.2 if i >= luecke else 0) for i in range(len(d))]
    for y, r in zip(pos, d.itertuples()):
        ax.plot([r.geld_ja / 1e6, r.geld_nein / 1e6], [y, y], color="#cfcfcf", lw=2, zorder=1)
        ax.text(7.05, y, f"{r.ja_volk:.1f} % Ja".replace(".", ","), va="center", fontsize=9, color=TEXT)
    ax.scatter(d.geld_ja / 1e6, pos, s=70, color=AQUA, edgecolor="white", lw=1.3, zorder=3, label="Ja-Lager")
    ax.scatter(d.geld_nein / 1e6, pos, s=62, color=VIOLETT, marker="s", edgecolor="white", lw=1.3, zorder=3, label="Nein-Lager")
    ax.set_yticks(pos, [kurz[a] for a in d.anr])
    ax.text(0, pos[-1] + 0.85, f"Seite mit mehr Geld gewann ({len(d) - luecke})", fontsize=9.5, fontweight="semibold")
    ax.text(0, luecke - 0.15, f"Seite mit mehr Geld verlor ({luecke})", fontsize=9.5, fontweight="semibold")
    ax.set(xlim=(-0.15, 7.9), ylim=(-0.7, pos[-1] + 1.6), xlabel="Deklarierte Einnahmen (Mio. Franken)")
    ax.set_xticks(range(0, 8))
    ax.xaxis.grid(True, color=RASTER, lw=0.8)
    ax.set_axisbelow(True)
    ax.legend(loc="lower right", bbox_to_anchor=(1, 1.0), ncol=2, frameon=False, handletextpad=0.3, borderaxespad=0.2)
    fig.text(0.02, 0.27 / 8.4, "* Beide Mietvorlagen weisen dieselben Beträge aus (gemeinsame Kampagne).", fontsize=8, color=GRAU)
    fertig(fig, "4_geld_seit_2024", "Die Seite mit mehr Geld gewann nur in der Hälfte der Fälle",
           f"Kampagnengeld bei {len(d)} Vorlagen, März 2024 bis März 2026", oben=0.895, unten=0.1, links=0.27, rechts=0.97)


if __name__ == "__main__":
    Z.mkdir(exist_ok=True)
    for f in (streuung, treffer, robust, geld):
        f()
