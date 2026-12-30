"""Kauft Geld Abstimmungen? Rechnet alle Zahlen der Studie aus dem Swissvotes-Datensatz.

Aufruf:  python code/analyse.py
Eingabe: data/swissvotes_dataset.csv
Ausgabe: ergebnisse/*.csv und ergebnisse/ergebnisse.json
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
from statsmodels.stats.proportion import proportion_confint

BASIS = Path(__file__).resolve().parent.parent
AUS = BASIS / "ergebnisse"
MIN_INSERATE = 10
SEED = 2026

ZAHLEN = {
    "rechtsform": "rechtsform", "br-pos": "br_pos", "volkja-proz": "ja_volk",
    "volk": "volksmehr", "annahme": "annahme", "ja-lager": "ja_lager",
    "nein-lager": "nein_lager", "inserate-total": "ins_total",
    "inserate-je-ausgabe": "ins_je_ausgabe", "inserate-ja": "ins_ja",
    "inserate-nein": "ins_nein", "inserate-jaanteil": "ins_anteil",
    "finanz-ja-tot": "geld_ja", "finanz-nein-tot": "geld_nein",
}


def lade():
    roh = pd.read_csv(BASIS / "data" / "swissvotes_dataset.csv", sep=";",
                      encoding="utf-8-sig", dtype=str, low_memory=False)
    d = roh[["anr", "datum", "titel_kurz_d"]].rename(columns={"titel_kurz_d": "titel"})
    for alt, neu in ZAHLEN.items():
        text = roh[alt].str.strip().str.replace("’", "", regex=False)
        d[neu] = pd.to_numeric(text.where(~text.isin([".", ""])), errors="raise")
    d["tag"] = pd.to_datetime(d["datum"], format="%d.%m.%Y")
    d["jahr"] = d["tag"].dt.year
    d["initiative"] = (d["rechtsform"] == 3).astype(int)
    d["ins_klar"] = d["ins_ja"] + d["ins_nein"]
    summe = d["geld_ja"] + d["geld_nein"]
    d["geld_anteil"] = (100 * d["geld_ja"] / summe).where(summe > 0)
    return d[(d["jahr"] >= 2013) & d["ja_volk"].notna() & (d["rechtsform"] != 5)].copy()


def auswahl(d, minimum=MIN_INSERATE):
    return d[d["ins_klar"] >= minimum].copy()


def modell(d, formel="ja_volk ~ ins_anteil + ja_lager + initiative"):
    """Lineare Regression, Standardfehler nach Abstimmungstag gruppiert."""
    if "initiative" in formel and d["initiative"].nunique() == 1:
        formel = formel.replace(" + initiative", "")
    gruppen = d["tag"].astype("int64")
    return smf.ols(formel, d).fit(cov_type="cluster", cov_kwds={"groups": gruppen}, use_t=True)


def je10(m, name="ins_anteil"):
    lo, hi = m.conf_int().loc[name]
    return {"je_10_punkte": 10 * m.params[name], "bereich_unten": 10 * lo, "bereich_oben": 10 * hi,
            "p": m.pvalues[name], "n": int(m.nobs)}


def trefferquote(sagt_ja, volksmehr):
    gueltig = sagt_ja.notna()
    k = int((sagt_ja[gueltig].astype(bool) == (volksmehr[gueltig] == 1)).sum())
    n = int(gueltig.sum())
    lo, hi = proportion_confint(k, n, method="wilson")
    return {"treffer": k, "n": n, "quote": 100 * k / n, "bereich_unten": 100 * lo, "bereich_oben": 100 * hi}


def seite(ja, nein):
    """True = mehr auf der Ja-Seite, False = mehr auf der Nein-Seite, leer = Gleichstand."""
    return pd.Series(np.where(ja > nein, True, np.where(ja < nein, False, None)), index=ja.index, dtype=object)


def kreuzvalidierung(d, formel):
    """Jeden Abstimmungstag einmal weglassen und vorhersagen. Mittlerer absoluter Fehler in Prozentpunkten."""
    fehler = []
    for tag in d["tag"].unique():
        rest, test = d[d["tag"] != tag], d[d["tag"] == tag]
        fehler.append((test["ja_volk"] - smf.ols(formel, rest).fit().predict(test)).abs())
    return float(pd.concat(fehler).mean())


def spearman(x, y, tage, runden=4000):
    """Rangkorrelation mit 95-%-Intervall aus Ziehungen ganzer Abstimmungstage."""
    d = pd.DataFrame({"x": x, "y": y, "tag": tage}).dropna()
    rho = stats.spearmanr(d["x"], d["y"]).statistic
    rng = np.random.default_rng(SEED)
    teile = [g[["x", "y"]].to_numpy() for _, g in d.groupby("tag")]
    werte = []
    for _ in range(runden):
        z = np.concatenate([teile[i] for i in rng.integers(0, len(teile), len(teile))])
        werte.append(stats.spearmanr(z[:, 0], z[:, 1]).statistic)
    lo, hi = np.nanpercentile(werte, [2.5, 97.5])
    return {"rho": float(rho), "bereich_unten": float(lo), "bereich_oben": float(hi), "n": len(d)}


def paare_zusammenlegen(d):
    """Vorlagen vom selben Tag mit identischen Inseratezahlen zählen einmal (Mittelwerte)."""
    return d.groupby(["tag", "ins_ja", "ins_nein"], as_index=False).agg(
        ja_volk=("ja_volk", "mean"), ja_lager=("ja_lager", "mean"),
        initiative=("initiative", "max"), ins_anteil=("ins_anteil", "first"))


def main():
    AUS.mkdir(exist_ok=True)
    alle = lade()
    mit_ins = alle[alle["ins_total"].notna()]
    h = auswahl(alle)
    e = {"auswahl": {
        "vorlagen_ab_2013": len(alle), "mit_inseratedaten": len(mit_ins),
        "hauptauswertung": len(h), "abstimmungstage": int(h["tag"].nunique()),
        "initiativen": int(h["initiative"].sum()), "behoerdenvorlagen": int((h["initiative"] == 0).sum())}}

    grund = np.where(alle["ins_total"].isna(), "keine Inseratedaten im Datensatz",
                     f"weniger als {MIN_INSERATE} klar positionierte Inserate")
    aus = alle.assign(grund=grund)[~alle.index.isin(h.index)]
    aus[["anr", "datum", "titel", "ins_ja", "ins_nein", "grund"]].to_csv(AUS / "ausgeschlossen.csv", index=False)

    # F1 Verteilung
    e["F1"] = {"ins_anteil_median": h["ins_anteil"].median(),
               "ins_eine_seite_mind_75_prozent": int(((h["ins_anteil"] >= 75) | (h["ins_anteil"] <= 25)).sum()),
               "n": len(h),
               "ins_median_initiativen": h.loc[h.initiative == 1, "ins_anteil"].median(),
               "ins_median_behoerden": h.loc[h.initiative == 0, "ins_anteil"].median(),
               "mehr_ja_inserate": int((h.ins_anteil > 50).sum()),
               "mehr_ja_inserate_volk_nein": int(((h.ins_anteil > 50) & (h.volksmehr == 0)).sum()),
               "mehr_nein_inserate": int((h.ins_anteil < 50).sum()),
               "mehr_nein_inserate_volk_ja": int(((h.ins_anteil < 50) & (h.volksmehr == 1)).sum())}

    # F2 Trefferquoten auf denselben Vorlagen
    p = pd.DataFrame({"Mehr Inserate": seite(h["ins_ja"], h["ins_nein"]),
                      "Grösseres Parteienlager": seite(h["ja_lager"], h["nein_lager"]),
                      "Position des Bundesrats": seite(-h["br_pos"], -1.5 + 0 * h["br_pos"])})
    e["F2_gleichstaende"] = {c: int(p[c].isna().sum()) for c in p}
    voll = p.notna().all(axis=1)
    f2 = pd.DataFrame({c: trefferquote(p.loc[voll, c], h.loc[voll, "volksmehr"]) for c in p}).T
    f2.to_csv(AUS / "F2_trefferquoten.csv", index_label="Regel")
    e["F2"] = f2.to_dict("index")
    streit = voll & (p["Mehr Inserate"] != p["Position des Bundesrats"])
    st = h[streit].assign(inserate_gewinnen=(p.loc[streit, "Mehr Inserate"].astype(bool) == (h.loc[streit, "volksmehr"] == 1)))
    st[["anr", "datum", "titel", "initiative", "ins_anteil", "ja_volk", "inserate_gewinnen"]].to_csv(AUS / "F2_streitfaelle.csv", index=False)
    e["F2_streitfaelle"] = {"n": len(st), "inserate_gewinnen": int(st["inserate_gewinnen"].sum()),
                            "bundesrat_gewinnt": int((~st["inserate_gewinnen"]).sum())}
    e["F2_streitfaelle"]["p_binomial"] = stats.binomtest(e["F2_streitfaelle"]["inserate_gewinnen"], len(st)).pvalue
    e["F2_volk_ja_staende_nein"] = h.loc[(h.volksmehr == 1) & (h.annahme == 0), "titel"].tolist()

    # F3 Hauptmodell
    haupt = modell(h)
    e["F3_haupt"] = je10(haupt) | {"r2": haupt.rsquared}
    # Ab dieser Grösse würde ein echter Effekt mit rund 80 % Wahrscheinlichkeit entdeckt (2,8 Standardfehler)
    e["F3_haupt"]["nachweisbar_ab"] = 10 * 2.8 * haupt.bse["ins_anteil"]
    # Rechenbeispiel für RECHENWEG.md: Biodiversitätsinitiative (Nr. 671)
    b = h[h["anr"] == "671"].iloc[0]
    e["beispiel_671"] = {k: b[k] for k in ("ins_ja", "ins_nein", "ins_anteil", "ja_lager", "ja_volk")} | {
        "modellwert": float(haupt.predict(h[h["anr"] == "671"]).iloc[0])}
    e["F3_ohne_kontrollen"] = je10(modell(h, "ja_volk ~ ins_anteil"))
    bereich = haupt.conf_int()
    pd.DataFrame({"koeffizient": haupt.params, "standardfehler": haupt.bse, "bereich_unten": bereich[0],
                  "bereich_oben": bereich[1], "p": haupt.pvalues}).to_csv(AUS / "F3_hauptmodell.csv", index_label="Variable")
    e["F3_vorhersagefehler"] = {
        "nur_durchschnitt": kreuzvalidierung(h, "ja_volk ~ 1"),
        "nur_inserate": kreuzvalidierung(h, "ja_volk ~ ins_anteil"),
        "parteien_und_rechtsform": kreuzvalidierung(h, "ja_volk ~ ja_lager + initiative"),
        "parteien_rechtsform_inserate": kreuzvalidierung(h, "ja_volk ~ ja_lager + initiative + ins_anteil")}
    X = h[["ins_anteil", "ja_lager", "initiative"]]
    e["F3_korrelation_der_erklaerenden"] = X.corr().round(2).to_dict()

    # Robustheit
    cook = haupt.get_influence().cooks_distance[0]
    einfluss = h[cook > 4 / len(h)]
    einfluss[["anr", "datum", "titel", "ins_anteil", "ja_lager", "ja_volk"]].to_csv(AUS / "F3_einflussreiche_faelle.csv", index=False)
    varianten = {
        "Hauptmodell": h,
        "Mindestens 1 Inserat": auswahl(alle, 1),
        "Mindestens 30 Inserate": auswahl(alle, 30),
        "Nur Volksinitiativen": h[h.initiative == 1],
        "Nur Behördenvorlagen": h[h.initiative == 0],
        "Nur 2013 bis 2019": h[h.jahr <= 2019],
        "Nur ab 2020": h[h.jahr >= 2020],
        "Nur knappe (45 bis 55 % Ja)": h[h.ja_volk.between(45, 55)],
        "Ohne einflussreiche Einzelfälle": h[cook <= 4 / len(h)],
        "Gemeinsame Kampagnen einmal": paare_zusammenlegen(h),
    }
    rob = pd.DataFrame({k: je10(modell(v)) for k, v in varianten.items()}).T
    rob.to_csv(AUS / "F3_robustheit.csv", index_label="Variante")
    e["F3_robustheit"] = rob.to_dict("index")

    # F4 Knappheit
    abstand = (h["ja_volk"] - 50).abs()
    e["F4_total"] = spearman(h["ins_total"], abstand, h["tag"])
    e["F4_je_ausgabe"] = spearman(h["ins_je_ausgabe"], abstand, h["tag"])

    # F5 Inserate und Geld, dazu Trefferquote des Geldes (Ergänzung)
    geld = alle[alle["geld_anteil"].notna()]
    beide = geld[geld["ins_klar"] >= MIN_INSERATE]
    e["F5"] = spearman(beide["ins_anteil"], beide["geld_anteil"], beide["tag"])
    einmal = geld.drop_duplicates(["tag", "geld_ja", "geld_nein"])
    e["geld"] = {"vorlagen": len(geld), "summe_mio": float((einmal["geld_ja"] + einmal["geld_nein"]).sum() / 1e6),
                 "treffer": trefferquote(seite(geld["geld_ja"], geld["geld_nein"]), geld["volksmehr"]),
                 "treffer_bundesrat": trefferquote(seite(-geld["br_pos"], -1.5 + 0 * geld["br_pos"]), geld["volksmehr"])}
    geld[["anr", "datum", "titel", "initiative", "geld_ja", "geld_nein", "geld_anteil", "ins_anteil", "ja_volk", "volksmehr", "annahme"]].to_csv(AUS / "geld_seit_2024.csv", index=False)

    mit_ins.groupby("jahr")["ins_total"].agg(vorlagen="count", median="median", mittel="mean").round(0).to_csv(AUS / "inserate_pro_jahr.csv")
    h[["anr", "datum", "titel", "initiative", "ins_ja", "ins_nein", "ins_anteil", "ja_lager", "nein_lager", "ja_volk", "volksmehr", "annahme"]].to_csv(AUS / "hauptauswertung.csv", index=False)
    (AUS / "ergebnisse.json").write_text(json.dumps(e, indent=2, ensure_ascii=False, default=float), encoding="utf-8")
    return e


if __name__ == "__main__":
    print(json.dumps(main(), indent=2, ensure_ascii=False, default=float))
