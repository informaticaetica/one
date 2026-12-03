#!/usr/bin/env python3
"""Genera l'EPUB di un libro o di una guida DocBook, pronto per Amazon KDP.

    python3 scripts/docbook2epub.py sezioni/guide/investire-metodo-appo/docbook/guida.xml kdp/investire.epub
    python3 scripts/docbook2epub.py ... --copertina copertina.jpg

Richiede pandoc. L'EPUB contiene il libro completo (non solo l'anteprima del sito):
non pubblicarlo fuori da Amazon se il libro è iscritto a KDP Select.
"""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path
import xml.etree.ElementTree as ET
from xml.etree import ElementInclude

DB = "{http://docbook.org/ns/docbook}"
ET.register_namespace("", "http://docbook.org/ns/docbook")
RADICE = Path(__file__).resolve().parent.parent

CSS = """
body { font-family: serif; line-height: 1.5; }
h1 { font-size: 1.6em; margin: 1.5em 0 1em; page-break-before: always; }
h2 { font-size: 1.25em; margin-top: 1.6em; }
h3 { font-size: 1.05em; margin-top: 1.3em; }
blockquote { margin: 1em 1.5em; font-style: italic; }
table { border-collapse: collapse; margin: 1em 0; font-size: 0.9em; }
th, td { border-bottom: 1px solid #999; padding: 0.3em 0.5em; text-align: left; vertical-align: top; }
p { margin: 0 0 0.8em; text-indent: 0; }
"""


def testo(el):
    return "".join(el.itertext()).strip()


def prepara(principale):
    """Unisce gli xi:include, numera capitoli e appendici e rende visibili i titoli dei sidebar."""
    cartella = principale.parent
    radice = ET.parse(principale).getroot()
    ElementInclude.include(radice, loader=lambda href, parse, encoding=None: (
        ET.parse(cartella / href).getroot() if parse == "xml" else (cartella / href).read_text(encoding="utf-8")))
    for el in radice.iter():
        tag = el.tag.replace(DB, "")
        if tag == "sidebar":
            # pandoc scarta il titolo dei sidebar («Cosa imparerai qui»): diventano sezioni
            el.tag = DB + "section"
            continue
        titolo = el.find(DB + "title")
        if titolo is None or not el.get("label"):
            continue
        if tag == "chapter":
            titolo.text = f"Capitolo {el.get('label')} — " + (titolo.text or "")
        elif tag == "appendix":
            titolo.text = f"Appendice {el.get('label')} — " + (titolo.text or "")
    return radice


def metadati(info):
    def campo(nome):
        e = info.find(DB + nome)
        return testo(e) if e is not None else ""
    autore = " ".join(testo(info.find(f"{DB}author/{DB}personname")).split())
    licenza = testo(info.find(f"{DB}legalnotice")) if info.find(f"{DB}legalnotice") is not None else ""
    edizione = campo("edition")
    def yaml(s):
        return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'
    righe = [
        f"title: {yaml(campo('title'))}",
        f"subtitle: {yaml(campo('subtitle'))}" if campo("subtitle") else "",
        f"author: {yaml(autore)}",
        "lang: it-IT",
        "toc-title: Indice",
        f"date: {yaml(campo('pubdate'))}" if campo("pubdate") else "",
        f"rights: {yaml(f'© {autore}. {licenza}. Edizione {edizione}.')}",
    ]
    return "\n".join(r for r in righe if r) + "\n"


MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio",
        "agosto", "settembre", "ottobre", "novembre", "dicembre"]


def data_iso(pubdate):
    """«Dicembre 2026» → «2026-12»: dc:date deve essere in formato ISO, o l'EPUB non è valido."""
    parti = pubdate.lower().split()
    if len(parti) == 2 and parti[0] in MESI and parti[1].isdigit():
        return f"{parti[1]}-{MESI.index(parti[0]) + 1:02d}"
    if len(parti) == 1 and parti[0].isdigit():
        return parti[0]
    return ""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("docbook", type=Path, help="file principale DocBook (libro.xml o guida.xml)")
    ap.add_argument("uscita", type=Path, help="file EPUB da creare")
    ap.add_argument("--copertina", type=Path, help="immagine di copertina (JPG, consigliati 1600×2560 px)")
    a = ap.parse_args()

    radice = prepara(a.docbook)
    info = radice.find(DB + "info")
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        (tmp / "libro.xml").write_bytes(ET.tostring(radice, encoding="utf-8"))
        (tmp / "metadati.yaml").write_text(metadati(info), encoding="utf-8")
        (tmp / "stile.css").write_text(CSS, encoding="utf-8")
        a.uscita.parent.mkdir(parents=True, exist_ok=True)
        comando = ["pandoc", "-f", "docbook", "-t", "epub3", str(tmp / "libro.xml"),
                   "-o", str(a.uscita), "--toc", "--toc-depth=1", "--split-level=1",
                   "--metadata-file", str(tmp / "metadati.yaml"), "--css", str(tmp / "stile.css")]
        pubdate = info.find(DB + "pubdate")
        iso = data_iso(testo(pubdate)) if pubdate is not None else ""
        if iso:
            (tmp / "epub.xml").write_text(f"<dc:date>{iso}</dc:date>\n", encoding="utf-8")
            comando += ["--epub-metadata", str(tmp / "epub.xml")]
        if a.copertina:
            comando += ["--epub-cover-image", str(a.copertina)]
        r = subprocess.run(comando, capture_output=True, text=True)
        if r.returncode:
            print(r.stderr, file=sys.stderr)
            return r.returncode
    print(f"EPUB creato: {a.uscita} ({a.uscita.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
