"""Pagine lette dal sito pubblico (tramite i rewrite di vercel.json del sito)."""
import json

from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_GET

from . import sito
from .models import Programma

# la CDN di Vercel tiene le risposte per un minuto: le modifiche compaiono sul sito entro 1-2 minuti
CACHE = "public, max-age=0, s-maxage=60, stale-while-revalidate=300"


def programmi():
    qs = Programma.objects.filter(pubblicato=True).prefetch_related("partenze", "temi", "giorni", "pratiche")
    return [sito.completa(p.come_dizionario()) for p in qs]


def con_cache(risposta):
    risposta["Cache-Control"] = CACHE
    return risposta


@require_GET
def viaggi_js(request):
    return con_cache(HttpResponse(sito.viaggi_js(programmi()), content_type="application/javascript; charset=utf-8"))


@require_GET
def scheda(request, slug):
    p = get_object_or_404(Programma.objects.prefetch_related("partenze", "temi", "giorni", "pratiche"), slug=slug)
    if not p.pubblicato and not request.user.is_staff:
        raise Http404
    return con_cache(HttpResponse(sito.scheda(sito.completa(p.come_dizionario()))))


@require_GET
def esporta(request):
    """Tutti i viaggi nella forma di strumenti/viaggi.json, per strumenti/genera-viaggi.py --da."""
    qs = Programma.objects.prefetch_related("partenze", "temi", "giorni", "pratiche")
    dati = {"_nota": "Esportato dal pannello Sabbie Arabe.", "programmi": [p.come_dizionario() for p in qs if p.pubblicato]}
    return con_cache(JsonResponse(dati, json_dumps_params={"ensure_ascii": False, "indent": 1}))


def home(request):
    return redirect("admin:viaggi_programma_changelist")
