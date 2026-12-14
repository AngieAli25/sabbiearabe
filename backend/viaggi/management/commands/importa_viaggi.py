"""Carica i viaggi da un file nella forma di strumenti/viaggi.json.

  python manage.py importa_viaggi                 usa viaggi/dati_iniziali.json
  python manage.py importa_viaggi percorso.json   un altro file
  --se-vuoto   non fa nulla se nel database c'è già almeno un viaggio (usato al deploy)
  --sostituisci  aggiorna i viaggi con lo stesso indirizzo invece di saltarli
"""
import json
from datetime import date
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction

from viaggi.models import MESI, Giorno, InfoPratica, Partenza, Programma, Tema

PREDEFINITO = Path(__file__).resolve().parents[2] / "dati_iniziali.json"


def leggi_date(x):
    """Ricava inizio e fine da testi come «26 mar – 3 apr 2027»; None se è una partenza ricorrente."""
    if x.get("ordine", "").startswith("9999"):
        return None, None
    pezzi = [p.split() for p in x["date"].split("–")]
    fine_p = pezzi[-1]
    anno_fine, mese_fine = int(fine_p[-1]), MESI.index(fine_p[-2]) + 1
    fine = date(anno_fine, mese_fine, int(fine_p[0]))
    ini_p = pezzi[0]
    if len(pezzi) == 1:
        return fine, None
    mese_ini = MESI.index(ini_p[1]) + 1 if len(ini_p) >= 2 else mese_fine
    anno_ini = int(ini_p[2]) if len(ini_p) >= 3 else anno_fine
    return date(anno_ini, mese_ini, int(ini_p[0])), fine


class Command(BaseCommand):
    help = "Carica i viaggi da un file JSON"

    def add_arguments(self, parser):
        parser.add_argument("file", nargs="?", default=str(PREDEFINITO))
        parser.add_argument("--se-vuoto", action="store_true")
        parser.add_argument("--sostituisci", action="store_true")

    @transaction.atomic
    def handle(self, file, se_vuoto, sostituisci, verbosity=1, **_):
        scrivi = self.stdout.write if verbosity else (lambda *a: None)
        if se_vuoto and Programma.objects.exists():
            scrivi("Ci sono già viaggi nel database: nessuna importazione.")
            return
        dati = json.loads(Path(file).read_text(encoding="utf-8"))
        for v in dati["programmi"]:
            esistente = Programma.objects.filter(slug=v["id"]).first()
            if esistente and not sostituisci:
                scrivi(f"salto {v['id']} (esiste già)")
                continue
            if esistente:
                esistente.delete()
            f = v.get("f", [])
            p = Programma.objects.create(
                slug=v["id"], vetrina=bool(v.get("vetrina")), titolo=v["titolo"], nome=v["nome"],
                nome_lungo=v.get("nome_lungo", v["nome"]), sottotitolo=v["sub"], tipo=v.get("tipo", ""),
                area=v["area"], paese=v["paese"], nord_africa="nordafrica" in f,
                mediterraneo="mediterraneo" in f, oriente="oriente" in f, prezzo=v["prezzo"],
                nota_quota=v.get("nota_quota", ""), singola=v.get("singola", ""), gruppo=v.get("gruppo", ""),
                impegno=v.get("impegno", ""), foto_alt=v.get("hero_alt", ""),
                foto_file=v.get("hero", "") if not v.get("hero", "").startswith("http") else "",
                card_file=v.get("card", "") if not v.get("card", "").startswith("http") else "",
                intro="\n\n".join(v.get("intro", [])), comprende="\n".join(v.get("comprende", [])),
                non_comprende="\n".join(v.get("non_comprende", [])),
            )
            for i, x in enumerate(v["partenze"]):
                inizio, fine = leggi_date(x)
                giorni = x.get("giorni")
                if inizio and fine and giorni == (fine - inizio).days + 1:
                    giorni = None  # si ricalcola dalle date
                Partenza.objects.create(
                    programma=p, posizione=i, inizio=inizio, fine=fine,
                    ricorrente="" if inizio else x["date"], giorni=giorni,
                    stato=x.get("stato", ""), nota=x.get("nota", ""),
                )
            for i, (titolo, testo) in enumerate(v.get("temi", [])):
                Tema.objects.create(programma=p, posizione=i, titolo=titolo, testo=testo)
            for i, (g, titolo, testo, pasti) in enumerate(v.get("programma", [])):
                Giorno.objects.create(programma=p, posizione=i, giorno=g, titolo=titolo, testo=testo, pasti=pasti)
            for i, (titolo, testo) in enumerate(v.get("pratiche", [])):
                InfoPratica.objects.create(programma=p, posizione=i, titolo=titolo, testo=testo)
            scrivi(f"importato {v['id']}")
