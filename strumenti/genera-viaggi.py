#!/usr/bin/env python3
"""Scrive in locale le schede viaggio (viaggio-<id>.html) e assets/js/viaggi.js.

Online il sito li riceve in tempo reale dal pannello (cartella backend/): questo script
serve per vedere il sito in locale e come copia di riserva.

Uso, dalla cartella del sito:
  python3 strumenti/genera-viaggi.py                         dati da strumenti/viaggi.json
  python3 strumenti/genera-viaggi.py --da http://127.0.0.1:8000   dati dal pannello (anche online)
  python3 strumenti/genera-viaggi.py --da ... --salva-json   aggiorna anche viaggi.json con i dati del pannello
L'HTML delle schede è in backend/viaggi/sito.py, lo stesso usato dal pannello.
"""
import argparse
import json
import sys
import urllib.request
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RADICE / "backend" / "viaggi"))
import sito  # noqa: E402

arg = argparse.ArgumentParser()
arg.add_argument("--da", help="indirizzo del pannello, es. https://sabbiearabe-admin.vercel.app")
arg.add_argument("--salva-json", action="store_true", help="con --da: riscrive strumenti/viaggi.json")
opz = arg.parse_args()

FILE_JSON = Path(__file__).parent / "viaggi.json"
if opz.da:
    with urllib.request.urlopen(opz.da.rstrip("/") + "/api/programmi.json", timeout=30) as r:
        DATI = json.load(r)
    if opz.salva_json:
        FILE_JSON.write_text(json.dumps(DATI, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("aggiornato strumenti/viaggi.json")
else:
    DATI = json.loads(FILE_JSON.read_text(encoding="utf-8"))
PROGRAMMI = [sito.completa(v) for v in DATI["programmi"]]

# le schede dei viaggi tolti vanno rimosse
for vecchia in RADICE.glob("viaggio-*.html"):
    if vecchia.stem[len("viaggio-"):] not in {v["id"] for v in PROGRAMMI}:
        vecchia.unlink()
        print("rimosso", vecchia.name)
for v in PROGRAMMI:
    (RADICE / f"viaggio-{v['id']}.html").write_text(sito.scheda(v), encoding="utf-8")
    print("scritto", f"viaggio-{v['id']}.html")
(RADICE / "assets/js/viaggi.js").write_text(sito.viaggi_js(PROGRAMMI), encoding="utf-8")
print("scritto assets/js/viaggi.js")
