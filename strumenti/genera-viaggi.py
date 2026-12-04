#!/usr/bin/env python3
"""Genera le schede viaggio (viaggio-<id>.html) e assets/js/viaggi.js da strumenti/viaggi.json.

Uso, dalla cartella del sito:  python3 strumenti/genera-viaggi.py
I dati dei viaggi si modificano solo in viaggi.json: home, pagina Viaggi e schede li leggono da qui.
Ogni programma ha una o più partenze; i campi intro, temi, programma, comprende, non_comprende
e pratiche sono facoltativi: se mancano, la scheda mostra date e stato e invita a chiedere il programma.
"""
import json
from html import escape
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
DATI = json.loads((Path(__file__).parent / "viaggi.json").read_text(encoding="utf-8"))
PROGRAMMI = DATI["programmi"]

e = lambda s: escape(str(s), quote=True)

SPRITE = """<svg width="0" height="0" style="position:absolute" aria-hidden="true">
  <symbol id="mark" viewBox="40 29 428 432" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" style="stroke-width:var(--tratto,9)">
    <circle cx="254" cy="245" r="206"/>
    <path d="M203 102.5A36 36 0 1 0 203 161.5A30 30 0 1 1 203 102.5z"/>
    <path d="M48 232C50.7 239.3 57.8 267.2 64 276C70.2 284.8 76.5 283.5 85 285C93.5 286.5 105 286.3 115 285C125 283.7 135 280.2 145 277C155 273.8 165 269.8 175 266C185 262.2 195 257.5 205 254C215 250.5 225 246.8 235 245C245 243.2 255 242 265 243C275 244 285.5 247.3 295 251C304.5 254.7 315.7 261.8 322 265C328.3 268.2 331.2 269.2 333 270"/>
    <path d="M77 287C80.8 289.5 91.2 298.2 100 302C108.8 305.8 120 308.2 130 310C140 311.8 150 312.8 160 313C170 313.2 180 311.8 190 311C200 310.2 210 309.7 220 308C230 306.3 240 303.8 250 301C260 298.2 270 294.7 280 291C290 287.3 300 283.7 310 279C320 274.3 330 267.7 340 263C350 258.3 360 254.3 370 251C380 247.7 390 244.2 400 243C410 241.8 420 242.7 430 244C440 245.3 455 249.8 460 251"/>
    <path d="M333 268C328 271.2 308.7 280 303 287C297.3 294 295.3 304 299 310C302.7 316 319 316 325 323C331 330 337.5 341 335 352C332.5 363 319.2 378.7 310 389C300.8 399.3 290 407.3 280 414C270 420.7 260 425.2 250 429C240 432.8 230 435.3 220 437C210 438.7 196.5 438.8 190 439C183.5 439.2 182.5 438.2 181 438"/>
  </symbol>
  <symbol id="luna" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M14 3.5a8.5 8.5 0 1 0 6.6 13.8A7 7 0 0 1 14 3.5z"/></symbol>
  <symbol id="sx" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M15 5l-7 7 7 7"/></symbol>
  <symbol id="dx" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M9 5l7 7-7 7"/></symbol>
</svg>"""

HEADER = """<header class="nav" id="nav">
  <div class="wrap">
    <a class="brand" href="index.html" aria-label="Sabbie Arabe, home">
      <svg aria-hidden="true"><use href="#mark"/></svg>
      <span>Sabbie Arabe<small>Viaggi tra culture e civiltà</small></span>
    </a>
    <ul class="menu" id="menu">
      <li><a href="viaggi.html" aria-current="page">Viaggi</a></li>
      <li><a href="chi-sono.html">Chi sono</a></li>
      <li><a href="contatti.html">Contatti</a></li>
    </ul>
    <a class="btn btn-ocra" href="contatti.html">Richiedi informazioni</a>
    <button class="burger" id="burger" aria-label="Apri il menu" aria-expanded="false" aria-controls="menu">
      <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M3 7h18M3 12h18M3 17h18"/></svg>
    </button>
  </div>
</header>"""

FOOTER = """<footer class="footer">
  <div class="wrap">
    <div class="foot">
      <div>
        <a class="brand" href="index.html" aria-label="Sabbie Arabe, home"><svg aria-hidden="true"><use href="#mark"/></svg><span>Sabbie Arabe<small>Viaggi tra culture e civiltà</small></span></a>
        <p class="claim">Viaggi culturali e naturalistici in Medio Oriente, Nord Africa e Mediterraneo.</p>
      </div>
      <div><h4>Viaggi</h4><ul><li><a href="viaggi.html#gruppo">Viaggi di gruppo</a></li><li><a href="viaggi.html#su-misura">Viaggi su misura</a></li><li><a href="viaggi.html#travel-planning">Travel planning</a></li></ul></div>
      <div><h4>Sabbie Arabe</h4><ul><li><a href="chi-sono.html">Chi sono</a></li><li><a href="contatti.html">Contatti</a></li><li><a href="#">Instagram</a></li><li><a href="#">Facebook</a></li></ul></div>
      <div><h4>Contatti</h4><ul><li><a href="mailto:info@sabbiearabe.it">info@sabbiearabe.it</a></li><li><a href="tel:+393297881077">+39 329 788 1077</a></li><li>Lun–Ven, 9:00–18:00</li></ul></div>
    </div>
    <div class="legale">
      <span>© 2026 Sabbie Arabe — P.IVA 04855300408</span>
      <span style="display:flex;gap:18px;flex-wrap:wrap"><a href="#">Privacy</a><a href="#">Cookie</a><span>Foto: Wikimedia Commons, licenze CC</span></span>
    </div>
  </div>
</footer>"""


def cta(v):
    return f"""<section class="chiusura" aria-label="Contatti">
  <div class="wrap">
    <div class="cta-box">
      <svg class="orizzonte" aria-hidden="true"><use href="#mark"/></svg>
      <div class="cta-top">
        <div>
          <h2>Hai domande su questo viaggio?</h2>
          <p>Scrivimi: ti racconto com'è organizzato e se è adatto a te. Ti rispondo personalmente.</p>
          <div class="cta-azioni">
            <a class="btn btn-ocra" href="contatti.html?viaggio={e(v['id'])}">Scrivimi una mail</a>
            <a class="btn btn-ghost" href="https://wa.me/393297881077">Contattami su WhatsApp</a>
          </div>
        </div>
        <form class="news" onsubmit="event.preventDefault();this.querySelector('small').textContent='Grazie! Ci sentiamo alla prossima mail.'">
          <label for="mail">Desidero ricevere ispirazioni di viaggio</label>
          <div class="campo"><input id="mail" type="email" placeholder="La tua email" required><button class="btn btn-ocra" type="submit">Iscriviti</button></div>
          <small>Riceverai una mail due volte al mese. Quando vorrai, potrai disiscriverti.</small>
        </form>
      </div>
    </div>
  </div>
</section>"""


def durata(v):
    gg = sorted({x["giorni"] for x in v["partenze"] if x.get("giorni")})
    if not gg:
        return "Da definire"
    return f"{gg[0]} giorni" if len(gg) == 1 else f"{gg[0]}–{gg[-1]} giorni"


def quota_label(v):
    return "Quota da" if v["prezzo"].startswith("€") else "Quota"


def scheda(v):
    completo = bool(v.get("programma"))
    date_hero = " · ".join(x["date"] for x in v["partenze"])
    date_lista = "\n".join(
        f"""          <li><b>{e(x['date'])}</b>{f'<span>{e(x["nota"])}</span>' if x.get('nota') else ''}{f'<em>{e(x["stato"])}</em>' if x.get('stato') else ''}</li>"""
        for x in v["partenze"])
    intro = v.get("intro") or [v["sub"]]
    prosa = f"""          <p class="lead">{e(intro[0])}</p>
""" + "\n".join(f"          <p>{e(x)}</p>" for x in intro[1:])
    temi = ""
    if v.get("temi"):
        temi = """      <ul class="temi">
""" + "\n".join(f"""        <li><svg aria-hidden="true"><use href="#luna"/></svg><b>{e(t)}</b><p>{e(d)}</p></li>""" for t, d in v["temi"]) + """
      </ul>
"""
    lista = lambda xs: "\n".join(f"            <li>{e(x)}</li>" for x in xs)
    if completo:
        giorni = "\n".join(
            f"""        <li class="giorno"><span class="n"><small>{'Giorni' if '–' in g else 'Giorno'}</small><b>{e(g)}</b></span><div><h3>{e(t)}</h3><p>{e(d)}</p>{f'<span class="pasti">{e(p)}</span>' if p else ''}</div></li>"""
            for g, t, d, p in v["programma"])
        programma = f"""      <div class="blocco" id="programma">
        <h2 class="h2">Il programma, giorno per giorno</h2>
        <ol class="programma">
{giorni}
        </ol>
      </div>
"""
    else:
        programma = f"""      <div class="blocco" id="programma">
        <h2 class="h2">Il programma</h2>
        <div class="in-arrivo">
          <p>Il programma dettagliato, giorno per giorno, sarà pubblicato a breve. Se questo viaggio ti interessa scrivimi: ti mando subito tappe, quote e condizioni.</p>
          <a class="btn btn-indaco" href="contatti.html?viaggio={e(v['id'])}">Chiedi il programma</a>
        </div>
      </div>
"""
    incluso = ""
    if v.get("comprende") or v.get("non_comprende"):
        incluso = f"""      <div class="blocco">
        <h2 class="h2">Che cosa è compreso</h2>
        <div class="incluso">
          <div><h3>La quota comprende</h3><ul>
{lista(v.get('comprende', []))}
          </ul></div>
          <div><h3>La quota non comprende</h3><ul>
{lista(v.get('non_comprende', []))}
          </ul></div>
        </div>
      </div>
"""
    pratiche = ""
    if v.get("pratiche"):
        righe = "\n".join(f"""        <div><dt>{e(t)}</dt><dd>{e(d)}</dd></div>""" for t, d in v["pratiche"])
        pratiche = f"""      <div class="blocco">
        <h2 class="h2">Da sapere prima di partire</h2>
        <dl class="pratiche">
{righe}
        </dl>
        <p class="nota-dati">Le informazioni su documenti e visti vanno verificate al momento dell'iscrizione: te le confermo io insieme al programma definitivo.</p>
      </div>
"""
    riep = [("Partenze" if len(v["partenze"]) > 1 else "Data", "<br>".join(e(x["date"]) for x in v["partenze"]))]
    riep.append(("Durata", durata(v)))
    for k, lab in (("gruppo", "Gruppo"), ("impegno", "Impegno"), ("singola", "Singola")):
        if v.get(k):
            riep.append((lab, e(v[k])))
    riep_html = "\n".join(f"        <div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in riep)
    nota = v.get("nota_quota", "Ti invio quota e condizioni insieme al programma. Chiedere informazioni non ti impegna in alcun modo.")
    prezzo_txt = "Quota a partire da" if v["prezzo"].startswith("€") else "Quota"
    descr = f"{v['nome_lungo']}: viaggio di gruppo Sabbie Arabe, {date_hero}, {durata(v)}."
    return f"""<!DOCTYPE html>
<!-- Pagina generata da strumenti/genera-viaggi.py: modifica viaggi.json, non questo file. -->
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(v['nome'])} — Viaggio di gruppo | Sabbie Arabe</title>
<meta name="description" content="{e(descr)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Marcellus&family=Jost:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/css/style.css?v=13">
<script>document.documentElement.classList.add("js")</script>
</head>
<body>

{SPRITE}

{HEADER}

<main>
<section class="page-hero">
  <img src="{e(v['hero'])}" alt="{e(v['hero_alt'])}" fetchpriority="high">
  <div class="wrap">
    <p class="kicker">{e(v.get('tipo', 'Viaggio in piccolo gruppo'))}</p>
    <h1>{e(v['nome_lungo'])}</h1>
    <p class="sub">{e(v['sub'])}</p>
    <div class="hero-meta">
      <span><em>{'Date' if len(v['partenze']) > 1 else 'Data'}</em><strong>{e(date_hero)}</strong></span>
      <span><em>Durata</em><strong>{durata(v)}</strong></span>
      <span><em>{quota_label(v)}</em><strong>{e(v['prezzo'])}</strong></span>
    </div>
  </div>
</section>

<section class="sezione">
  <div class="wrap scheda-grid">
    <div>
      <span class="occhiello">Il viaggio</span>
      <div class="prosa">
{prosa}
      </div>
{temi}
      <div class="blocco">
        <h2 class="h2">{'Le partenze' if len(v['partenze']) > 1 else 'La partenza'}</h2>
        <ul class="date-partenza">
{date_lista}
        </ul>
      </div>

{programma}
{incluso}
{pratiche}
    </div>

    <aside class="riepilogo" aria-label="Riepilogo del viaggio">
      <h2>{e(v['titolo'])}</h2>
      <dl>
{riep_html}
      </dl>
      <div class="prezzo"><span>{prezzo_txt}</span><strong>{e(v['prezzo'])}</strong></div>
      <a class="btn btn-ocra" href="contatti.html?viaggio={e(v['id'])}">Chiedi disponibilità</a>
      {'<a class="btn btn-linea" href="#programma">Leggi il programma</a>' if completo else ''}
      <small>{e(nota)}</small>
    </aside>
  </div>
</section>

<section class="partenze" aria-labelledby="altri-t">
  <div class="wrap">
    <div class="sec-head">
      <h2 id="altri-t">Le altre partenze di gruppo</h2>
    </div>
  </div>
  <div class="track track-pad" id="track" data-escludi="{e(v['id'])}"></div>
  <div class="wrap">
    <div class="track-ctrl">
      <button class="round" id="tPrev" aria-label="Scorri indietro"><svg><use href="#sx"/></svg></button>
      <button class="round" id="tNext" aria-label="Scorri avanti"><svg><use href="#dx"/></svg></button>
      <div class="progress" aria-hidden="true"><i id="tBar"></i></div>
      <a class="btn btn-ocra" href="viaggi.html#gruppo">Tutti i viaggi</a>
    </div>
  </div>
</section>

{cta(v)}
</main>

{FOOTER}

<script src="assets/js/viaggi.js"></script>
<script src="assets/js/site.js?v=2"></script>
<script src="assets/js/scheda.js"></script>
</body>
</html>
"""


def viaggi_js():
    """Una voce per partenza, in ordine di data; le partenze settimanali in fondo."""
    voci = []
    for v in PROGRAMMI:
        for i, x in enumerate(v["partenze"]):
            voci.append({
                "k": f"{v['id']}-{i + 1}", "id": v["id"], "titolo": v["titolo"], "nome": v["nome"],
                "area": v["area"], "f": v["f"], "sub": v["sub"], "date": x["date"], "g": x["g"], "m": x["m"],
                "giorni": x.get("giorni"), "prezzo": v["prezzo"], "hero": v["hero"], "card": v["card"],
                "paese": v["paese"], "stato": x.get("stato", ""), "nota": x.get("nota", ""),
                "vetrina": bool(v.get("vetrina")) and i == 0, "ordine": x["ordine"]})
    voci.sort(key=lambda o: o["ordine"])
    righe = ["  " + json.dumps({k: o[k] for k in o if k != "ordine"}, ensure_ascii=False, separators=(",", ":")) for o in voci]
    return ("/* Generato da strumenti/genera-viaggi.py a partire da viaggi.json: non modificare a mano. */\n"
            "const viaggi=[\n" + ",\n".join(righe) + "\n];\n")


# le schede dei viaggi tolti da viaggi.json vanno rimosse
for vecchia in RADICE.glob("viaggio-*.html"):
    if vecchia.stem[len("viaggio-"):] not in {v["id"] for v in PROGRAMMI}:
        vecchia.unlink()
        print("rimosso", vecchia.name)
for v in PROGRAMMI:
    v.setdefault("hero", f"assets/img/hero-{v['id']}.webp")
    v.setdefault("card", f"assets/img/card-{v['id']}.webp")
    (RADICE / f"viaggio-{v['id']}.html").write_text(scheda(v), encoding="utf-8")
    print("scritto", f"viaggio-{v['id']}.html")
(RADICE / "assets/js/viaggi.js").write_text(viaggi_js(), encoding="utf-8")
print("scritto assets/js/viaggi.js")
