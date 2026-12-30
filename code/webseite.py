"""Baut die Studienseite für politswiss.ch aus ergebnisse/.

Aufruf:  python code/webseite.py <Pfad zu politswiss>
Schreibt site/geldstudie/ (Seite und Downloads). Danach im politswiss-Repo:
         node tools/studien-seite.js && node tools/suche-index.js
Kopf, Stile, Fuss und Skript kommen aus site/klimastudie/index.html, damit die Seiten gleich aussehen.
"""
import csv
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

BASIS = Path(__file__).resolve().parent.parent
E = json.loads((BASIS / "ergebnisse" / "ergebnisse.json").read_text(encoding="utf-8"))
STAND = "30.12.2026"
URL = "https://politswiss.ch/geldstudie/"
TITEL = "Kauft Geld Abstimmungen? Eine Auswertung von 114 Vorlagen · PolitSwiss"
BESCHREIBUNG = ("Hängen Inserate und Kampagnengeld mit dem Ausgang von Volksabstimmungen zusammen? Auswertung von 114 "
                "eidgenössischen Vorlagen seit 2013, mit Grenzen, Gegenargumenten und Daten zum Nachrechnen.")
CODEBUCH = "https://swissvotes.ch/page/dataset/codebook-de.pdf"
APS = "https://swissvotes.ch/attachments/5c92d3d2c9c0fa13d478622d0be53e255b6203c2536eb8462124b5725d04476c"
SRF = "https://www.srf.ch/news/schweiz/urnengang-vom-27-september-fast-acht-millionen-franken-fuer-den-abstimmungskampf-budgetiert"

KURZ = {"665": "13. AHV-Rente", "666": "Renteninitiative", "667": "Prämien-Entlastung", "668": "Kostenbremse",
        "669": "Körperliche Unversehrtheit", "670": "Stromgesetz", "671": "Biodiversität", "672": "BVG-Reform",
        "673": "Autobahnausbau", "674": "Mietrecht: Untermiete*", "675": "Mietrecht: Eigenbedarf*", "676": "EFAS",
        "677": "Umweltverantwortung", "678": "Zweitliegenschaften", "679": "E-ID 2025", "680": "Service citoyen",
        "681": "Initiative für eine Zukunft", "683": "SRG-Initiative", "684": "Klimafonds", "685": "Individualbesteuerung"}

STIL = """
:root { --d1: #2f6fb3; --d2: #b8690f; --d3: #0a8a6c; --d4: #7a4fb0; }
:root:not([data-theme="light"]) { --d1: #5b9bd8; --d2: #d08a34; --d3: #2fa58a; --d4: #a583d6; }
.legende { display: flex; flex-wrap: wrap; gap: 6px 20px; list-style: none; font-family: var(--font); font-size: 13px; margin-bottom: 14px; }
.legende li { font-family: var(--font); font-size: 13px; line-height: 1.4; display: flex; align-items: center; gap: 7px; }
.marke { display: inline-block; width: 10px; height: 10px; flex: none; }
.m1, .m3 { border-radius: 50%; } .m1 { background: var(--d1); } .m2 { background: var(--d2); transform: rotate(45deg); width: 9px; height: 9px; }
.m3 { background: var(--d3); } .m4 { background: var(--d4); }
.streu { display: grid; grid-template-columns: 34px 1fr; grid-template-rows: auto 24px auto; font-size: 12px; color: var(--muted); }
.streu-y { position: relative; } .streu-y span { position: absolute; right: 8px; transform: translateY(-50%); }
.streu-x { grid-column: 2; position: relative; } .streu-x span { position: absolute; top: 5px; transform: translateX(-50%); }
.streu-x span, .streu-y span { white-space: nowrap; }
.streu-titel { grid-column: 2; text-align: center; padding-top: 2px; }
.feld { position: relative; aspect-ratio: 10 / 7; background-image: linear-gradient(var(--line) 1px, transparent 1px), linear-gradient(90deg, var(--line) 1px, transparent 1px);
        background-size: 100% 20%, 20% 100%; border-right: 1px solid var(--line); border-bottom: 1px solid var(--line); }
.feld .mitte-x, .feld .mitte-y { position: absolute; } .feld .mitte-x { left: 50%; top: 0; bottom: 0; border-left: 1.5px dashed var(--muted); }
.feld .mitte-y { top: 50%; left: 0; right: 0; border-top: 1.5px dashed var(--muted); }
.pkt { position: absolute; width: 10px; height: 10px; margin: -5px 0 0 -5px; box-shadow: 0 0 0 1.5px var(--white); }
.pkt.m2 { width: 9px; height: 9px; margin: -4.5px 0 0 -4.5px; } .pkt.an { z-index: 3; box-shadow: 0 0 0 2.5px var(--text); }
.ecke { position: absolute; font-size: 12px; color: var(--muted); max-width: 46%; line-height: 1.35; } .ecke.lo { left: 8px; top: 6px; } .ecke.ru { right: 8px; bottom: 6px; text-align: right; }
.name { position: absolute; font-size: 12px; color: var(--text); white-space: nowrap; line-height: 1; transform: translateY(-50%); background: color-mix(in srgb, var(--white) 78%, transparent); padding: 1px 2px; }
.tipp { position: absolute; z-index: 5; pointer-events: none; background: var(--text); color: var(--bg); font-size: 12.5px; line-height: 1.4; padding: 6px 9px; border-radius: 4px; max-width: 230px; }
.spur { position: relative; height: 22px; } .spur i { position: absolute; }
.spur .null { top: -5px; bottom: -5px; border-left: 1.5px dashed var(--muted); }
.spur .strich { top: 10px; height: 2px; background: var(--navy); border-radius: 1px; } .spur .strich.grau { background: var(--line-strong); }
.spur .punkt { top: 5px; width: 12px; height: 12px; margin-left: -6px; border-radius: 50%; background: var(--navy); box-shadow: 0 0 0 2px var(--white); }
.spur .punkt.m3, .spur .punkt.m4 { top: 6px; width: 10px; height: 10px; margin-left: -5px; transform: none; } .spur .punkt.m3 { background: var(--d3); } .spur .punkt.m4 { background: var(--d4); border-radius: 0; }
.gruppe { font-size: 13px; font-weight: 700; margin: 14px 0 2px; } .gruppe:first-child { margin-top: 0; }
.b-wert strong { color: var(--text); }
.balken.eng { gap: 4px; }
.tabelle-hoch { max-height: 420px; overflow: auto; margin-top: 8px; }
.meinung .these { font-family: var(--font-serif); font-size: 21px; font-weight: 600; line-height: 1.35; margin-bottom: 12px; }
p.text a, li a, .name a, .b-lab a { text-decoration: underline; text-underline-offset: 2px; text-decoration-color: var(--line-strong); }
p.text a:hover, li a:hover, .name a:hover, .b-lab a:hover { color: var(--red); text-decoration-color: var(--red); }
@media (max-width: 560px) { .pkt, .pkt.m1 { width: 8px; height: 8px; margin: -4px 0 0 -4px; } .pkt.m2 { width: 7px; height: 7px; margin: -3.5px 0 0 -3.5px; } .feld { aspect-ratio: 1; }
    .name, .ecke { font-size: 11px; } .name.breit { display: none; } .chart { padding: 14px 12px 10px; } }
"""

SKRIPT = """
<script>
// Zeigt im Streudiagramm die Vorlage, die dem Zeiger am nächsten liegt (Punkte überlappen sich teilweise).
(function(){
    var feld = document.querySelector(".feld"); if(!feld) return;
    var punkte = Array.prototype.slice.call(feld.querySelectorAll(".pkt")), aktiv = null, tipp = null;
    function weg(){ if(aktiv){ aktiv.classList.remove("an"); aktiv = null; } if(tipp){ tipp.remove(); tipp = null; } }
    function zeig(e){
        var r = feld.getBoundingClientRect(), mx = e.clientX - r.left, my = e.clientY - r.top, best = null, d = 26 * 26;
        punkte.forEach(function(p){
            var dx = p.offsetLeft + p.offsetWidth / 2 - mx, dy = p.offsetTop + p.offsetHeight / 2 - my, q = dx * dx + dy * dy;
            if(q < d){ d = q; best = p; }
        });
        if(best === aktiv) return;
        weg(); if(!best) return;
        aktiv = best; best.classList.add("an");
        tipp = document.createElement("div"); tipp.className = "tipp"; tipp.textContent = best.dataset.t; feld.appendChild(tipp);
        var x = best.offsetLeft + 16, y = best.offsetTop - tipp.offsetHeight - 6;
        if(x + tipp.offsetWidth > feld.clientWidth) x = best.offsetLeft - tipp.offsetWidth - 6;
        tipp.style.left = Math.max(0, x) + "px"; tipp.style.top = Math.max(0, y) + "px";
    }
    feld.addEventListener("pointermove", function(e){ if(e.pointerType === "mouse") zeig(e); });
    feld.addEventListener("pointerdown", zeig);
    feld.addEventListener("pointerleave", function(e){ if(e.pointerType === "mouse") weg(); });
    document.addEventListener("pointerdown", function(e){ if(!feld.contains(e.target)) weg(); });
})();
</script>"""


def z(x, n=1, plus=False):
    return (f"{x:+.{n}f}" if plus else f"{x:.{n}f}").replace(".", ",").replace("-", "−")


def lies(name):
    with open(BASIS / "ergebnisse" / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def link(url, text):
    return f'<a href="{url}" rel="noreferrer">{text}</a>'


ARCHIV = {}  # Swissvotes-Nummer -> Seite im Abstimmungsarchiv von PolitSwiss, gefüllt in lade_archiv()


def lade_archiv(site):
    """Ab 2022 hat jede Vorlage eine eigene Seite, ältere stehen in der Archivliste (?nr=)."""
    seite = (site / "abstimmungen" / "index.html").read_text(encoding="utf-8")
    slugs = dict(re.findall(r'"(\d{4}-\d\d-\d\d\|.*)": "([a-z0-9-]+)"', seite))
    for v in json.loads((site / "shared" / "data" / "abstimmungen.json").read_text(encoding="utf-8"))["vorlagen"]:
        ARCHIV[v["quelle_url"].split("/vote/")[1]] = f'../abstimmungen/{slugs[v["datum"] + "|" + v["titel"]]}/index.html'
    for nr in re.findall(r'"nr":\s*"([\d.]+)"', (site / "abstimmungen" / "archiv-1848-2021.js").read_text(encoding="utf-8")):
        ARCHIV[nr] = f"../abstimmungen/index.html?nr={float(nr):g}"


def vorlage(anr, text):
    """Jede erwähnte Abstimmung führt ins Archiv. Dort steht auch der Link zu Swissvotes."""
    return f'<a href="{ARCHIV[f"{float(anr):.2f}"]}">{text}</a>'


def streudiagramm():
    zeilen = lies("hauptauswertung.csv")
    punkte = []
    for r in zeilen:
        x, y, ini = float(r["ins_anteil"]), float(r["ja_volk"]), r["initiative"] == "1"
        t = f'{r["titel"]} ({r["datum"][-4:]}): {z(x, 0)} % der Inserate für Ja, {z(y)} % Ja an der Urne'
        punkte.append(f'<span class="pkt {"m1" if ini else "m2"}" style="left:{x:.2f}%;top:{100 - y:.2f}%" data-t="{html.escape(t)}"></span>')
    namen = {"568": ("Abzocker-Initiative", 1.8, 3.2, 0), "665": ("13. AHV-Rente", 1.8, 0, 0), "671": ("Biodiversität", 1.8, 0, 0),
             "639": ("E-ID 2021", -1.8, -3.2, 1), "666": ("Renteninitiative", 0, -4.6, 2)}
    marken = []
    for r in zeilen:
        if r["anr"] in namen:
            text, dx, dy, art = namen[r["anr"]]
            x, y = float(r["ins_anteil"]) + dx, 100 - float(r["ja_volk"]) - dy
            schub = ("translateY(-50%)", "translate(-100%, -50%)", "translate(-50%, -50%)")[art]
            breit = " breit" if r["anr"] in ("665", "671", "639") else ""  # auf dem Handy ausgeblendet, dort zu eng
            marken.append(f'<span class="name{breit}" style="left:{x:.2f}%;top:{y:.2f}%;transform:{schub}">{vorlage(r["anr"], text)}</span>')
    tab = "".join(f'<tr><td>{r["datum"]}</td><td>{vorlage(r["anr"], html.escape(r["titel"]))}</td>'
                  f'<td>{z(float(r["ins_anteil"]), 0)} %</td><td>{z(float(r["ja_volk"]))} %</td></tr>' for r in reversed(zeilen))
    a = E["auswahl"]
    ys = "".join(f'<span style="top:{100 - v}%">{v}</span>' for v in range(0, 101, 20))
    xs = "".join(f'<span style="left:{v}%">{v}</span>' for v in range(0, 101, 20))
    return f"""<figure class="chart" data-kein-glossar><figcaption class="chart-titel">Anteil der Ja-Inserate und Ja-Anteil an der Urne (%), jeder Punkt eine Vorlage</figcaption>
<ul class="legende"><li><span class="marke m1"></span>Volksinitiativen ({a["initiativen"]})</li><li><span class="marke m2"></span>Vorlagen der Behörden ({a["behoerdenvorlagen"]})</li></ul>
<div class="streu" role="group" aria-label="Streudiagramm mit {a["hauptauswertung"]} Vorlagen. Die Punkte streuen breit: Viele Vorlagen mit viel Ja-Werbung wurden abgelehnt, einige mit wenig Ja-Werbung angenommen. Alle Werte stehen in der Tabelle darunter.">
<div class="streu-y" aria-hidden="true">{ys}</div><div class="feld"><i class="mitte-x"></i><i class="mitte-y"></i>
{"".join(punkte)}
{"".join(marken)}
<span class="ecke lo">Ja trotz mehr Nein-Werbung</span><span class="ecke ru">Nein trotz mehr Ja-Werbung</span></div>
<div class="streu-x" aria-hidden="true">{xs}</div><div class="streu-titel">Anteil der Ja-Inserate (%), senkrecht: Ja-Anteil an der Urne (%)</div></div>
<p class="chart-quelle">Punkt berühren oder mit der Maus darüberfahren zeigt die Vorlage. Namen und Tabelle führen ins Abstimmungsarchiv. Daten: {link("https://swissvotes.ch/page/dataset", "Swissvotes")}, Stand 30.11.2026 (CC BY 4.0), eigene Berechnung.</p>
<details class="daten"><summary>Daten als Tabelle ({len(zeilen)} Vorlagen)</summary><div class="tabelle-hoch"><table><thead><tr><th>Datum</th><th>Vorlage</th><th>Ja-Inserate</th><th>Ja-Anteil</th></tr></thead><tbody>{tab}</tbody></table></div></details></figure>"""


def trefferbalken():
    zeilen = []
    for name, lab in (("Mehr Inserate", "Seite mit mehr Inseraten"), ("Grösseres Parteienlager", "Seite mit dem grösseren Parteienlager"), ("Position des Bundesrats", "Seite des Bundesrats")):
        v = E["F2"][name]
        wert = f'{v["quote"]:.0f} % ({v["bereich_unten"]:.0f}–{v["bereich_oben"]:.0f})'
        hl = " hl" if name == "Mehr Inserate" else ""
        zeilen.append(f'<div class="b-zeile" title="{lab}: {wert}"><span class="b-lab">{lab}</span><span class="b-spur"><span class="b-bar{hl}" style="width:{v["quote"]:.1f}%"></span></span><span class="b-wert">{wert}</span></div>')
    n = int(E["F2"]["Mehr Inserate"]["n"])
    return f"""<figure class="chart" data-kein-glossar><figcaption class="chart-titel">Wie oft gewann diese Seite an der Urne? (% von {n} Vorlagen)</figcaption><div class="balken" role="img" aria-label="Trefferquoten der drei Regeln">
{chr(10).join(zeilen)}
</div>
<p class="chart-quelle">Volle Breite: 100 %. In Klammern: 95-%-Unsicherheitsbereich. Gezählt wird das Volksmehr. Zwei Vorlagen mit gleich vielen Ja- und Nein-Inseraten sind nicht mitgezählt.</p></figure>"""


def bereiche():
    lo, hi = -2.5, 3.0
    pos = lambda v: 100 * (v - lo) / (hi - lo)

    def zeile(lab, v, grau=False):
        wert = f'<strong>{z(v["je_10_punkte"], 1, True)}</strong> ({z(v["bereich_unten"], 1, True)} bis {z(v["bereich_oben"], 1, True)})'
        return (f'<div class="b-zeile"><span class="b-lab">{lab}</span><span class="spur"><i class="null" style="left:{pos(0):.1f}%"></i>'
                f'<i class="strich" style="left:{pos(v["bereich_unten"]):.1f}%;width:{pos(v["bereich_oben"]) - pos(v["bereich_unten"]):.1f}%"></i>'
                f'<i class="punkt" style="left:{pos(v["je_10_punkte"]):.1f}%"></i></span><span class="b-wert">{wert}</span></div>')
    rob = E["F3_robustheit"]
    tab = "".join(f'<tr><td>{k}</td><td>{z(v["je_10_punkte"], 2, True)}</td><td>{z(v["bereich_unten"], 2, True)} bis {z(v["bereich_oben"], 2, True)}</td><td>{v["n"]:.0f}</td></tr>' for k, v in rob.items())
    return f"""<figure class="chart" data-kein-glossar><figcaption class="chart-titel">Unterschied im Ja-Anteil je 10 Prozentpunkte mehr Ja-Inserate (in Prozentpunkten)</figcaption><div class="balken" role="img" aria-label="Ohne weitere Merkmale plus {z(E["F3_ohne_kontrollen"]["je_10_punkte"])}, mit Parteistärke und Rechtsform {z(E["F3_haupt"]["je_10_punkte"])} Prozentpunkte">
{zeile("Nur die Inserate betrachtet", E["F3_ohne_kontrollen"])}
{zeile("Mit Parteistärke und Rechtsform", E["F3_haupt"])}
</div>
<p class="chart-quelle">Punkt: Schätzwert. Linie und Klammer: 95-%-Unsicherheitsbereich. Gestrichelt: null, also kein Zusammenhang.</p>
<details class="daten"><summary>Alle Gegenproben als Tabelle</summary><table><thead><tr><th>Auswahl</th><th>Je 10 Punkte</th><th>Bereich (95 %)</th><th>Vorlagen</th></tr></thead><tbody>{tab}</tbody></table></details></figure>"""


def geld():
    d = lies("geld_seit_2024.csv")
    for r in d:
        r["ja"], r["nein"] = float(r["geld_ja"]) / 1e6, float(r["geld_nein"]) / 1e6
        r["gewinnt"] = (r["ja"] > r["nein"]) == (float(r["volksmehr"]) == 1)
    d.sort(key=lambda r: -max(r["ja"], r["nein"]))
    skala = 7

    def zeile(r):
        a, b = sorted((r["ja"], r["nein"]))
        t = f'{KURZ[r["anr"]]}: Ja-Lager {z(r["ja"], 2)} Mio., Nein-Lager {z(r["nein"], 2)} Mio. Franken, {z(float(r["ja_volk"]))} % Ja'
        return (f'<div class="b-zeile" title="{t}"><span class="b-lab">{vorlage(r["anr"], KURZ[r["anr"]])}</span><span class="spur"><i class="strich grau" style="left:{100 * a / skala:.1f}%;width:{100 * (b - a) / skala:.1f}%"></i>'
                f'<i class="punkt m3" style="left:{100 * r["ja"] / skala:.1f}%"></i><i class="punkt m4" style="left:{100 * r["nein"] / skala:.1f}%"></i></span><span class="b-wert">{z(float(r["ja_volk"]))} % Ja</span></div>')
    g, v = [r for r in d if r["gewinnt"]], [r for r in d if not r["gewinnt"]]
    tab = "".join(f'<tr><td>{vorlage(r["anr"], KURZ[r["anr"]])}</td><td>{z(r["ja"], 2)}</td><td>{z(r["nein"], 2)}</td><td>{z(float(r["ja_volk"]))} %</td></tr>' for r in d)
    return f"""<figure class="chart" data-kein-glossar><figcaption class="chart-titel">Deklarierte Einnahmen beider Lager und Resultat, {len(d)} Vorlagen</figcaption>
<ul class="legende"><li><span class="marke m3"></span>Ja-Lager</li><li><span class="marke m4"></span>Nein-Lager</li></ul>
<div class="balken eng" role="group" aria-label="Bei {len(g)} Vorlagen gewann die Seite mit mehr Geld, bei {len(v)} verlor sie. Alle Werte stehen in der Tabelle darunter.">
<div class="gruppe">Seite mit mehr Geld gewann ({len(g)})</div>
{chr(10).join(map(zeile, g))}
<div class="gruppe">Seite mit mehr Geld verlor ({len(v)})</div>
{chr(10).join(map(zeile, v))}
</div>
<p class="chart-quelle">Skala von 0 bis {skala} Millionen Franken. März 2024 bis März 2026. * Beide Mietvorlagen weisen dieselben Beträge aus (gemeinsame Kampagne). Daten: Swissvotes, Angaben der Kampagnen an die Eidgenössische Finanzkontrolle.</p>
<details class="daten"><summary>Daten als Tabelle</summary><table><thead><tr><th>Vorlage</th><th>Ja-Lager (Mio. Fr.)</th><th>Nein-Lager (Mio. Fr.)</th><th>Ja-Anteil</th></tr></thead><tbody>{tab}</tbody></table></details></figure>"""


def inhalt(groessen):
    a, f1, f2, st = E["auswahl"], E["F1"], E["F2"], E["F2_streitfaelle"]
    h, o, cv, g = E["F3_haupt"], E["F3_ohne_kontrollen"], E["F3_vorhersagefehler"], E["geld"]
    knapp = E["F3_robustheit"]["Nur knappe (45 bis 55 % Ja)"]
    return f"""<main>
<div class="wrap">
    <div class="head">
        <div class="kicker">Studie</div>
        <h1>Kauft Geld Abstimmungen?</h1>
        <p>Was {a["hauptauswertung"]} eidgenössische Vorlagen über Werbung, Geld und Resultate zeigen. Die Studie prüft, ob die Seite mit mehr Inseraten oder mehr
           Kampagnengeld an der Urne häufiger gewinnt.</p>
        <div class="hinweis">
            <strong>Eine Studie von Aaron Veider</strong>, der auch PolitSwiss betreibt. Diese Seite zeigt die <strong>Ergebnisse</strong> der Studie. Die
            <strong>persönliche Empfehlung</strong> des Autors steht davon getrennt in einem eigenen Kasten am Ende der Seite und ist nicht Teil des neutralen
            PolitSwiss-Angebots (Kompass, Parteien, Abstimmungen). Die Studie ist nicht fachlich begutachtet.
        </div>
    </div>
</div>

<div class="wrap schmal">
<section aria-labelledby="t-kurz">
    <h2 id="t-kurz">Das Wichtigste in Kürze</h2>
    <p class="text">Dass Werbung Abstimmungen «kauft», lässt sich mit diesen Daten nicht zeigen. Dass sie nichts bewirkt, aber auch nicht.</p>
    <div class="kacheln">
        <div class="kachel"><strong>{z(o["je_10_punkte"], 1, True)}</strong><span>Prozentpunkte Ja je 10 Punkte mehr Ja-Inserate, wenn man nur die Inserate betrachtet</span></div>
        <div class="kachel"><strong>{z(h["je_10_punkte"], 1, True)}</strong><span>mit Parteistärke und Rechtsform: kein klarer Zusammenhang mehr ({z(h["bereich_unten"], 1, True)} bis {z(h["bereich_oben"], 1, True)})</span></div>
        <div class="kachel"><strong>{f2["Mehr Inserate"]["quote"]:.0f} %</strong><span>der Abstimmungen gewann die Seite mit mehr Inseraten</span></div>
        <div class="kachel"><strong>{f2["Position des Bundesrats"]["quote"]:.0f} %</strong><span>gewann die Seite des Bundesrats, ebenso oft das grössere Parteienlager</span></div>
        <div class="kachel"><strong>{g["treffer"]["treffer"]} von {g["treffer"]["n"]}</strong><span>Vorlagen von März 2024 bis März 2026 gewann die Seite mit mehr deklariertem Geld</span></div>
    </div>
</section>

<section aria-labelledby="t-wie">
    <h2 id="t-wie">So wurde gerechnet</h2>
    <ol class="schritte">
        <li><strong>Plan zuerst</strong>Fragen, Auswahl und Rechenregeln wurden festgelegt, bevor der Datensatz geöffnet wurde. Spätere Änderungen stehen mit Grund im Analyseplan (im Paket zum Nachrechnen). Der Geldvergleich («{g["treffer"]["treffer"]} von {g["treffer"]["n"]}») kam erst nachträglich dazu.</li>
        <li><strong>Öffentliche Daten</strong>{link("https://swissvotes.ch/page/dataset", "Swissvotes")} der Universität Bern: Resultate, Parolen, Inserate aus {link(CODEBUCH, "rund 50 Printmedien")} seit 2013, Kampagnengeld seit 2024.</li>
        <li><strong>{a["hauptauswertung"]} Vorlagen</strong>{a["initiativen"]} Volksinitiativen und {a["behoerdenvorlagen"]} Vorlagen der Behörden, März 2013 bis Juni 2026, mit mindestens 10 klaren Ja- oder Nein-Inseraten.</li>
        <li><strong>Doppelt gerechnet</strong>Eine zweite, unabhängig geschriebene Rechnung kommt bei den wichtigsten Zahlen auf dasselbe.</li>
    </ol>
</section>

<section aria-labelledby="t-werbung">
    <h2 id="t-werbung">Gewinnt, wer mehr wirbt?</h2>
    <p class="text">Oft nicht. Bei {f1["mehr_ja_inserate"]} Vorlagen gab es mehr Ja- als Nein-Inserate, {f1["mehr_ja_inserate_volk_nein"]} davon lehnte das Volk trotzdem ab. Umgekehrt sagte
       das Volk bei {f1["mehr_nein_inserate_volk_ja"]} von {f1["mehr_nein_inserate"]} Vorlagen Ja, obwohl mehr für ein Nein geworben wurde.</p>
    {streudiagramm()}
    <p class="text">Werbung ist meist einseitig: Bei {f1["ins_eine_seite_mind_75_prozent"]} von {f1["n"]} Vorlagen stammten mindestens drei Viertel der Inserate von derselben Seite. Volksinitiativen haben es schwerer.
       In der Mitte der Rangliste (Median) warben bei ihnen nur {f1["ins_median_initiativen"]:.0f} % der Inserate für ein Ja, bei Vorlagen der Behörden {f1["ins_median_behoerden"]:.0f} %.</p>
</section>

<section aria-labelledby="t-treffer">
    <h2 id="t-treffer">Was sagt das Resultat besser voraus?</h2>
    {trefferbalken()}
    <p class="text">Am deutlichsten wird es dort, wo die Mehrheit der Inserate gegen den Bundesrat warb. Das war {st["n"]}-mal der Fall: <strong>{st["bundesrat_gewinnt"]}-mal gewann der Bundesrat,
       {st["inserate_gewinnen"]}-mal die Seite mit mehr Inseraten.</strong></p>
</section>

<section aria-labelledby="t-modell">
    <h2 id="t-modell">Was bleibt, wenn man die Parteien mitrechnet?</h2>
    <p class="text">Vorlagen mit starker Unterstützung der Parteien haben meist auch mehr Ja-Inserate. Man muss beides trennen. Eine Regression rechnet deshalb alle Merkmale
       gleichzeitig ein. Dann ist <strong>kein klarer Zusammenhang mehr nachweisbar</strong>: Der Unsicherheitsbereich enthält die Null.</p>
    {bereiche()}
    <p class="text">Dasselbe zeigt ein Vorhersagetest. Wer das Resultat nur aus Parteistärke und Rechtsform schätzt, liegt im Schnitt {z(cv["parteien_und_rechtsform"])} Prozentpunkte daneben. Mit den
       Inseraten dazu sind es ebenfalls {z(cv["parteien_rechtsform_inserate"])}.</p>
    <p class="text">Von neun Gegenproben weicht eine ab: Bei den {knapp["n"]:.0f} knappen Vorlagen (45 bis 55 % Ja) ging mehr Ja-Werbung mit etwas weniger Ja-Stimmen einher. Das ist mit
       Vorsicht zu lesen, denn diese Gruppe ist klein und nach dem Resultat ausgewählt.</p>
</section>

<section aria-labelledby="t-geld">
    <h2 id="t-geld">Und das Geld selbst?</h2>
    <p class="text">Seit 2024 müssen Kampagnen ihre Einnahmen offenlegen. Für {g["vorlagen"]} Vorlagen liegen Zahlen vor, zusammen {z(g["summe_mio"])} Millionen Franken. Die Seite mit mehr Geld gewann
       {g["treffer"]["treffer"]}-mal, die Seite des Bundesrats {g["treffer_bundesrat"]["treffer"]}-mal. Mit so wenigen Fällen ist das nur eine Momentaufnahme.</p>
    <p class="text">Es fehlen die Vorlagen ab Juni 2026, weil der Datensatz dazu noch keine Beträge enthält. Darunter ist die Kampagne mit dem bis August 2026 höchsten gemeldeten Budget: die Initiative
       {vorlage(686, "«Keine 10-Millionen-Schweiz»")} mit {link(SRF, "16,27 Millionen Franken")}. Dort hatte die
       Nein-Seite mehr Geld und gewann.</p>
    {geld()}
</section>

<section aria-labelledby="t-gegen">
    <h2 id="t-gegen">Gegenargumente und andere Studien</h2>
    <ul class="text">
        <li><strong>Geld wirkt doch.</strong> {link("https://archive-ouverte.unige.ch/unige:148423", "Jaquet, Sciarini und Gava")} untersuchten 323 eidgenössische Vorlagen und finden, dass
            Kampagnenausgaben beiden Lagern nützen, den Herausforderern der Regierung sogar stärker. <em>Unsicher: nur die Zusammenfassung geprüft.</em></li>
        <li><strong>Sehr grosse Kampagnen könnten eine Ausnahme sein.</strong> {link("https://www.anneepolitique.swiss/static_files/2016_zumofen.pdf", "Zumofen (2016, Universität Bern)")} nutzte in einer Masterarbeit für 2013 bis 2015 Inserate aus derselben
            Sammlung, verglich aber ähnliche Kantone. Insgesamt zeigt die Arbeit keinen klaren Effekt, bei Kampagnen mit mehr als 1200 Inseraten aber einen deutlichen. Dieser Befund beruht auf nur 22 Kantonsvergleichen. <em>Unsicher: nur Auszüge geprüft.</em></li>
        <li><strong>Werbung kann Einzelne überzeugen.</strong> {link("https://onlinelibrary.wiley.com/doi/10.1111/spsr.70056", "Barbieri")} findet bei einer Klimavorlage Wirkungen, vor allem bei Personen,
            die sehr viel Werbung sehen konnten. <em>Unsicher: nur die Zusammenfassung geprüft.</em></li>
        <li><strong>Beide Seiten heben sich auf.</strong> Wenn beide Lager werben, kann sich die Wirkung ausgleichen. «Kein Zusammenhang» hiesse dann nicht «keine Wirkung».</li>
        <li><strong>Geld wirkt früher,</strong> zum Beispiel beim Sammeln von Unterschriften. Das misst diese Studie nicht.</li>
        <li><strong>Ähnlicher Befund.</strong> {link("https://www.letemps.ch/en/switzerland/in-charts-does-money-buy-happiness-in-politics-a-comparison-of-campaign-budgets-in-recent-federal-votes", "Le Temps")}
            verglich im November 2026 die Budgets von 24 Vorlagen: Breite Bündnisse und die Haltung des Bundesrats zählten mehr als Geld. <em>Gelesen bis zur Bezahlschranke.</em></li>
    </ul>
</section>

<section aria-labelledby="t-grenzen">
    <h2 id="t-grenzen">Grenzen der Studie</h2>
    <div class="grenzen"><ul class="text">
        <li><strong>Korrelation ist nicht Ursache.</strong> Wer eine Niederlage fürchtet, wirbt vielleicht mehr. Dann sieht Werbung wirkungslos aus, obwohl sie Schlimmeres verhindert hat.</li>
        <li><strong>Kleine Wirkungen bleiben möglich.</strong> Eine Verschiebung von 25 auf 75 % Ja-Inserate könnte mit bis zu {z(5 * h["bereich_oben"])} Prozentpunkten mehr Ja verbunden sein. Bei knappen Abstimmungen kann das entscheiden.</li>
        <li><strong>Vielleicht wird zu viel herausgerechnet.</strong> Beeinflussen dieselben Geldgeber auch die Parolen der Parteien, verdeckt die Parteistärke einen Teil der Wirkung.</li>
        <li><strong>Bundesrat und Art der Vorlage sind nicht trennbar.</strong> Der Bundesrat lehnte seit 2013 jede Volksinitiative im Datensatz ab und befürwortete jede andere Vorlage. Die {f2["Position des Bundesrats"]["quote"]:.0f} % erreicht also auch die einfache Regel «Initiativen scheitern, Behördenvorlagen gehen durch».</li>
        <li><strong>Inserate sind nicht die ganze Kampagne.</strong> Plakate, Online-Werbung und Versände fehlen. Die Zahl der Inserate nimmt {link(APS, "seit 2020 deutlich ab")}.</li>
        <li><strong>Beim Geld gibt es Lücken.</strong> Offenlegen muss nur, wer {link(SRF, "mehr als 50 000 Franken")} aufwendet. Die Angaben stammen von den Kampagnen selbst.</li>
        <li>Die Studie ist die Arbeit eines Einzelnen und nicht fachlich begutachtet.</li>
    </ul></div>
</section>

<section aria-labelledby="t-dl">
    <h2 id="t-dl">Ergebnisse zum Herunterladen</h2>
    <div class="dls">
<a class="dl" href="downloads/{PDF}" download><strong>Ganze Studie</strong><span>Ergebnisse, Grenzen und der Rechenweg mit Beispiel auf {groessen["seiten"]} Seiten.</span><em>PDF · {groessen["pdf"]} MB</em></a>
<a class="dl" href="downloads/{ZIP}" download><strong>Paket zum Nachrechnen</strong><span>Analyseplan, Code (Python), Daten, alle Tabellen und Grafiken.</span><em>ZIP · {groessen["zip"]} MB</em></a>
<a class="dl" href="https://github.com/FreakySneaky787/geld-und-abstimmungen" rel="noreferrer"><strong>Alles auf GitHub</strong><span>Öffentliches Repository mit Text, Code, Daten und Änderungsverlauf.</span><em>GitHub</em></a>
    </div>
    <p class="chart-quelle">Weiterverwenden erlaubt: eigene Texte und Grafiken der Studie, auch in den PDF, unter {link("https://creativecommons.org/licenses/by/4.0/deed.de", "CC BY 4.0")} (Aaron Veider, politswiss.ch), eigener Programmcode unter MIT-Lizenz. Die Daten von Swissvotes stehen ebenfalls unter CC BY 4.0.</p>
</section>

<aside class="meinung" aria-labelledby="t-meinung">
    <span class="label">Meinung des Autors</span>
    <h2 id="t-meinung">Persönliche Empfehlung von Aaron Veider</h2>
    <p class="these">Geld sollte nicht ganze Abstimmungen entscheiden.</p>
    <p class="text"><strong>Empfehlung: mehr Transparenz.</strong> Kampagnen sollen ihre Finanzierung schon unterhalb der heutigen Schwelle von 50 000 Franken offenlegen müssen.</p>
    <p class="text">Das ist eine Wertung, kein Ergebnis der Studie und nicht Teil des neutralen PolitSwiss-Angebots. Die Studie zeigt nicht, dass Geld heute Abstimmungen entscheidet. Sie kann es für
       knappe Abstimmungen aber auch nicht ausschliessen, unter anderem weil unsichtbar bleibt, was unter der Schwelle liegt. Mehr Transparenz würde den Einfluss von Geld nicht verhindern, aber besser überprüfbar machen.</p>
    <p class="text"><strong>Preis und Gegenposition:</strong> Kleine Komitees hätten mehr Aufwand. Kampagnen brauchen zudem Geld, um Stimmberechtigte zu erreichen und zu informieren, und wer dafür bezahlt, beteiligt
       sich an der politischen Debatte. Man kann deshalb auch finden, dass die heutige Schwelle genügt.</p>
</aside>
<div data-teilen></div>
</div>
</main>"""


PDF = "01_Studie_Geld_und_Abstimmungen_Aaron_Veider.pdf"
ZIP = "02_Geldstudie_Nachrechnen_Aaron_Veider.zip"


def ersetze(s, muster, neu, anzahl=1, regex=False):
    s, n = re.subn(muster if regex else re.escape(muster), lambda _: neu, s)
    if n != anzahl:
        raise SystemExit(f"Vorlage hat sich geändert: {n} statt {anzahl} Treffer für {muster[:60]!r}")
    return s


def main(politswiss):
    ziel = Path(politswiss).resolve() / "site" / "geldstudie"
    lade_archiv(ziel.parent)
    dl = ziel / "downloads"
    dl.mkdir(parents=True, exist_ok=True)
    shutil.copy(BASIS / "Studie_Geld_und_Abstimmungen.pdf", dl / PDF)
    subprocess.run(["git", "-C", str(BASIS), "archive", "--format=zip", "-9", "--prefix=geld-und-abstimmungen/", "-o", str(dl / ZIP), "HEAD"], check=True)
    seiten = len(re.findall(rb"/Type\s*/Page\b(?!s)", (dl / PDF).read_bytes()))
    mb = lambda p: z(max(0.1, p.stat().st_size / 1e6))
    groessen = {"pdf": mb(dl / PDF), "zip": mb(dl / ZIP), "seiten": seiten}

    s = (ziel.parent / "klimastudie" / "index.html").read_text(encoding="utf-8")
    alt_titel = re.search(r"<title>(.*?)</title>", s)[1]
    alt_text = re.search(r'<meta name="description" content="(.*?)">', s)[1]
    s = ersetze(s, alt_titel, TITEL, 2)
    s = ersetze(s, alt_text, BESCHREIBUNG, 2)
    s = ersetze(s, "https://politswiss.ch/klimastudie/", URL, 2)
    s = ersetze(s, "@media print {", STIL.strip() + "\n@media print {")
    s = ersetze(s, r"(?s)<main>.*</main>", inhalt(groessen), regex=True)
    s = ersetze(s, "Feedback%3A%20Klimastudie", "Feedback%3A%20Geldstudie")
    s = ersetze(s, r'<span class="sitemap-hier">Klimawandel</span>(\s*<a href="\.\./geldstudie/index\.html">[^<]*</a>)?',
                '<a href="../klimastudie/index.html">Klimawandel</a>\n                <span class="sitemap-hier">Geld und Abstimmungen</span>', regex=True)
    s = ersetze(s, r"Stand der Studie: [\d.]+", f"Stand der Studie: {STAND}", regex=True)
    s = ersetze(s, '<script src="../shared/js/site.js', SKRIPT.strip() + '\n<script src="../shared/js/site.js')
    (ziel / "index.html").write_text(s, encoding="utf-8")
    print(ziel / "index.html", len(s) // 1000, "kB;", groessen)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
