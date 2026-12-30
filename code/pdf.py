"""Erzeugt Studie_Geld_und_Abstimmungen.pdf aus STUDIE.md und RECHENWEG.md.

Aufruf:  python code/pdf.py [Pfad zu Chromium]
Braucht: pip install markdown, Chromium ab Version 131 und die Schrift Inter.
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import markdown

BASIS = Path(__file__).resolve().parent.parent
STIL = """
@page { size: A4; margin: 18mm 20mm 20mm; @bottom-center { content: counter(page) " / " counter(pages); font: 6pt Inter, sans-serif; color: #555; } }
body { font: 9.6pt/1.55 Inter, Arial, sans-serif; color: #111; margin: 0; }
h1 { font-size: 21pt; margin: 0 0 4pt; } h2 { font-size: 13.5pt; margin: 20pt 0 7pt; } h3 { font-size: 10.5pt; margin: 14pt 0 5pt; }
h1, h2, h3 { line-height: 1.25; break-after: avoid; } p { margin: 0 0 8pt; } li { margin-bottom: 4pt; }
a { color: #0b57c2; text-decoration: none; } img { display: block; width: 100%; break-inside: avoid; }
table { border-collapse: collapse; width: 100%; font-size: 8.4pt; margin: 4pt 0 10pt; } table { break-inside: avoid; }
th, td { text-align: left; padding: 5pt 6pt; border-bottom: .5pt solid #ddd; vertical-align: top; } th { border-bottom-color: #111; }
code, pre { font-family: "DejaVu Sans Mono", monospace; font-size: 8pt; overflow-wrap: anywhere; }
pre { background: #f5f5f5; padding: 8pt; white-space: pre-wrap; }
blockquote { border: .75pt solid #555; border-radius: 4pt; margin: 14pt 0 0; padding: 12pt; break-inside: avoid; }
blockquote h2 { margin-top: 0; } .neu { break-before: page; }
"""


def html(datei):
    s = markdown.markdown((BASIS / datei).read_text(encoding="utf-8"), extensions=["tables", "fenced_code", "sane_lists"])
    # Verweise auf Dateien im Repository funktionieren im PDF nicht: nur der Text bleibt
    s = re.sub(r'<a href="(?!https?:)[^"]*">(.*?)</a>', r"\1", s)
    # Zahl und Einheit nicht trennen
    return re.sub(r"(\d) %", "\\1\u00a0%", s)


def main(chromium="chromium"):
    seite = (f'<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>Kauft Geld Abstimmungen?</title><base href="{BASIS.as_uri()}/">'
             f'<style>{STIL}</style></head><body>{html("STUDIE.md")}<div class="neu">{html("RECHENWEG.md")}</div></body></html>')
    with tempfile.TemporaryDirectory() as t:
        quelle = Path(t) / "studie.html"
        quelle.write_text(seite, encoding="utf-8")
        subprocess.run([chromium, "--headless", "--no-sandbox", "--no-pdf-header-footer", "--allow-file-access-from-files",
                        f"--print-to-pdf={BASIS / 'Studie_Geld_und_Abstimmungen.pdf'}", quelle.as_uri()], check=True)


if __name__ == "__main__":
    main(*sys.argv[1:2])
