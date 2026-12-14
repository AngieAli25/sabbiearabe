"""Viaggi di Sabbie Arabe: un programma con le sue partenze e, se c'è, il programma completo."""
from datetime import date

from django.conf import settings
from django.db import models

MESI = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"]

PAESI = [
    ("marocco", "Marocco"),
    ("algeria", "Algeria"),
    ("tunisia", "Tunisia"),
    ("egitto", "Egitto"),
    ("giordania", "Giordania"),
    ("arabia-saudita", "Arabia Saudita"),
    ("oman", "Oman"),
    ("emirati", "Emirati Arabi"),
    ("socotra", "Socotra"),
    ("uzbekistan", "Uzbekistan"),
    ("altro", "Altro"),
]

STATI = [
    ("", "—"),
    ("Iscrizioni aperte", "Iscrizioni aperte"),
    ("Ultimi posti", "Ultimi posti"),
    ("Confermato", "Confermato"),
    ("Completo", "Completo"),
]


def righe(testo):
    return [r.strip() for r in (testo or "").splitlines() if r.strip()]


def paragrafi(testo):
    return [" ".join(p.split()) for p in (testo or "").replace("\r", "").split("\n\n") if p.strip()]


def in_webp(campo, larghezza):
    """Ridimensiona una foto appena caricata e la converte in WebP, per non appesantire il sito."""
    if not campo or getattr(campo, "_committed", True):
        return
    from io import BytesIO
    from pathlib import Path

    from django.core.files.base import ContentFile
    from PIL import Image, ImageOps

    img = ImageOps.exif_transpose(Image.open(campo)).convert("RGB")
    img.thumbnail((larghezza, larghezza * 2))
    uscita = BytesIO()
    img.save(uscita, "WEBP", quality=82, method=6)
    campo.save(Path(campo.name).stem + ".webp", ContentFile(uscita.getvalue()), save=False)


class Programma(models.Model):
    slug = models.SlugField(
        "indirizzo della pagina", max_length=80, unique=True,
        help_text="Diventa viaggio-<indirizzo>.html. Solo lettere minuscole, numeri e trattini. Meglio non cambiarlo dopo la pubblicazione.",
    )
    pubblicato = models.BooleanField("pubblicato sul sito", default=True)
    vetrina = models.BooleanField(
        "in vetrina in home", default=False,
        help_text="Compare nel carosello grande in cima alla home (la prima partenza).",
    )

    titolo = models.CharField("titolo breve", max_length=80, help_text="Il titolo grande in home, es. «Tutto deserto».")
    nome = models.CharField("nome", max_length=120, help_text="Il nome nelle card e nei menu, es. «Tutto deserto: Algeri e Tadrart».")
    nome_lungo = models.CharField("nome completo", max_length=160, help_text="Il titolo della scheda viaggio.")
    sottotitolo = models.TextField("frase di presentazione", help_text="Una o due frasi sotto il titolo.")
    tipo = models.CharField("tipo di viaggio", max_length=160, blank=True, help_text="Es. «Tour in piccolo gruppo con accompagnatore dall'Italia».")

    area = models.CharField("area", max_length=60, help_text="Come compare sulla card, es. «Algeria» o «Egitto».")
    paese = models.CharField("paese nell'atlante", max_length=30, choices=PAESI, help_text="In quale terra compare nella pagina Viaggi.")
    nord_africa = models.BooleanField("filtro Nord Africa", default=False)
    mediterraneo = models.BooleanField("filtro Mediterraneo", default=False)
    oriente = models.BooleanField("filtro Medio Oriente e Asia", default=False)

    prezzo = models.CharField("quota", max_length=40, default="Su richiesta", help_text="Es. «€ 1.570» oppure «Su richiesta».")
    nota_quota = models.TextField("nota sulla quota", blank=True)
    singola = models.CharField("supplemento singola", max_length=120, blank=True)
    gruppo = models.CharField("gruppo", max_length=120, blank=True, help_text="Es. «Da 8 a 16 partecipanti».")
    impegno = models.CharField("impegno", max_length=120, blank=True, help_text="Es. «Adatto a tutti».")

    foto = models.ImageField(
        "foto grande", upload_to="viaggi", max_length=400, blank=True,
        help_text="Orizzontale, almeno 2000 px di larghezza, meno di 4 MB. Se manca resta quella già sul sito.",
    )
    foto_card = models.ImageField(
        "foto della card", upload_to="viaggi", max_length=400, blank=True,
        help_text="Facoltativa: se manca la card usa la foto grande.",
    )
    foto_alt = models.CharField("descrizione della foto", max_length=200, help_text="Cosa si vede, per chi non vede l'immagine.")
    foto_file = models.CharField("foto grande già sul sito", max_length=200, blank=True, help_text="Percorso nel sito, es. assets/img/hero-oman.webp.")
    card_file = models.CharField("foto card già sul sito", max_length=200, blank=True)

    intro = models.TextField("introduzione", blank=True, help_text="Separa i paragrafi con una riga vuota.")
    comprende = models.TextField("la quota comprende", blank=True, help_text="Una voce per riga.")
    non_comprende = models.TextField("la quota non comprende", blank=True, help_text="Una voce per riga.")

    aggiornato = models.DateTimeField("ultima modifica", auto_now=True)

    class Meta:
        verbose_name = "viaggio"
        verbose_name_plural = "viaggi"
        ordering = ["nome"]

    def __str__(self):
        return self.nome

    def save(self, *args, **kwargs):
        in_webp(self.foto, 2200)
        in_webp(self.foto_card, 1000)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return f"{settings.SITO_URL}/viaggio-{self.slug}.html"

    def come_dizionario(self, solo_future=True):
        """Il viaggio nella forma di strumenti/viaggi.json, letta da sito.py."""
        oggi = date.today()
        partenze = [p for p in self.partenze.all() if not (solo_future and p.passata(oggi))]
        v = {
            "id": self.slug, "titolo": self.titolo, "nome": self.nome, "nome_lungo": self.nome_lungo,
            "area": self.area, "f": [k for k, on in (("nordafrica", self.nord_africa), ("mediterraneo", self.mediterraneo), ("oriente", self.oriente)) if on],
            "paese": self.paese, "sub": self.sottotitolo, "partenze": [p.come_dizionario() for p in partenze],
            "prezzo": self.prezzo, "hero_alt": self.foto_alt,
        }
        if self.vetrina:
            v["vetrina"] = True
        hero = self.foto.url if self.foto else self.foto_file
        card = self.foto_card.url if self.foto_card else (self.foto.url if self.foto else self.card_file)
        if hero:
            v["hero"] = hero
        if card:
            v["card"] = card
        for campo in ("tipo", "gruppo", "impegno", "singola", "nota_quota"):
            if getattr(self, campo):
                v[campo] = getattr(self, campo)
        if self.intro:
            v["intro"] = paragrafi(self.intro)
        temi = [[t.titolo, t.testo] for t in self.temi.all()]
        giorni = [[g.giorno, g.titolo, g.testo, g.pasti] for g in self.giorni.all()]
        pratiche = [[i.titolo, i.testo] for i in self.pratiche.all()]
        if temi:
            v["temi"] = temi
        if giorni:
            v["programma"] = giorni
        if righe(self.comprende):
            v["comprende"] = righe(self.comprende)
        if righe(self.non_comprende):
            v["non_comprende"] = righe(self.non_comprende)
        if pratiche:
            v["pratiche"] = pratiche
        return v


class Partenza(models.Model):
    programma = models.ForeignKey(Programma, on_delete=models.CASCADE, related_name="partenze")
    posizione = models.PositiveIntegerField("posizione", default=0, db_index=True)
    inizio = models.DateField("dal", null=True, blank=True)
    fine = models.DateField("al", null=True, blank=True)
    ricorrente = models.CharField(
        "oppure partenze ricorrenti", max_length=80, blank=True,
        help_text="Al posto delle date, es. «Partenze ogni sabato» o «Partenze settimanali».",
    )
    giorni = models.PositiveSmallIntegerField("giorni", null=True, blank=True, help_text="Se vuoto, si calcola dalle date.")
    stato = models.CharField("stato", max_length=40, choices=STATI, blank=True)
    nota = models.CharField("nota", max_length=160, blank=True, help_text="Es. «In campo tendato».")

    class Meta:
        verbose_name = "partenza"
        verbose_name_plural = "partenze"
        ordering = ["posizione", "inizio", "id"]

    def __str__(self):
        return self.date_testo()

    def clean(self):
        from django.core.exceptions import ValidationError
        if not self.inizio and not self.ricorrente:
            raise ValidationError("Indica la data di inizio oppure le partenze ricorrenti.")
        if self.inizio and self.fine and self.fine < self.inizio:
            raise ValidationError({"fine": "La data di fine viene prima di quella di inizio."})

    def passata(self, oggi):
        ultimo = self.fine or self.inizio
        return bool(ultimo and ultimo < oggi)

    def date_testo(self):
        a, b = self.inizio, self.fine
        if not a:
            return self.ricorrente
        if not b or b == a:
            return f"{a.day} {MESI[a.month - 1]} {a.year}"
        if a.year != b.year:
            return f"{a.day} {MESI[a.month - 1]} {a.year} – {b.day} {MESI[b.month - 1]} {b.year}"
        if a.month != b.month:
            return f"{a.day} {MESI[a.month - 1]} – {b.day} {MESI[b.month - 1]} {b.year}"
        return f"{a.day} – {b.day} {MESI[b.month - 1]} {b.year}"

    def come_dizionario(self):
        a, b = self.inizio, self.fine
        if a:
            g, m, ordine = str(a.day), f"{MESI[a.month - 1]} {a.year}", a.isoformat()
            giorni = self.giorni or ((b - a).days + 1 if b else None)
        else:
            testo = self.ricorrente.strip()
            dopo = testo.lower().split("ogni ", 1)
            g, m = "Ogni", (dopo[1].strip() if len(dopo) == 2 and dopo[1].strip() else "settimana")
            ordine, giorni = f"9999-{self.programma_id:06d}", self.giorni
        d = {"date": self.date_testo(), "g": g, "m": m, "giorni": giorni, "ordine": ordine}
        if self.stato:
            d["stato"] = self.stato
        if self.nota:
            d["nota"] = self.nota
        return d


class Tema(models.Model):
    programma = models.ForeignKey(Programma, on_delete=models.CASCADE, related_name="temi")
    posizione = models.PositiveIntegerField("posizione", default=0, db_index=True)
    titolo = models.CharField("titolo", max_length=120)
    testo = models.TextField("testo")

    class Meta:
        verbose_name = "punto forte"
        verbose_name_plural = "punti forti"
        ordering = ["posizione", "id"]

    def __str__(self):
        return self.titolo


class Giorno(models.Model):
    programma = models.ForeignKey(Programma, on_delete=models.CASCADE, related_name="giorni")
    posizione = models.PositiveIntegerField("posizione", default=0, db_index=True)
    giorno = models.CharField("giorno", max_length=20, help_text="Es. «1» oppure «3-4».")
    titolo = models.CharField("tappa", max_length=160)
    testo = models.TextField("descrizione")
    pasti = models.CharField("pasti e pernottamento", max_length=160, blank=True, help_text="Es. «Pensione completa · Campo tendato».")

    class Meta:
        verbose_name = "giorno del programma"
        verbose_name_plural = "programma giorno per giorno"
        ordering = ["posizione", "id"]

    def __str__(self):
        return f"Giorno {self.giorno}: {self.titolo}"


class InfoPratica(models.Model):
    programma = models.ForeignKey(Programma, on_delete=models.CASCADE, related_name="pratiche")
    posizione = models.PositiveIntegerField("posizione", default=0, db_index=True)
    titolo = models.CharField("titolo", max_length=120)
    testo = models.TextField("testo")

    class Meta:
        verbose_name = "informazione pratica"
        verbose_name_plural = "informazioni pratiche"
        ordering = ["posizione", "id"]

    def __str__(self):
        return self.titolo
