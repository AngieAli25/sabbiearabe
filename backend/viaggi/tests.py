from datetime import date, timedelta

from django.core.management import call_command
from django.test import TestCase

from .models import Partenza, Programma


class Test(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("importa_viaggi", verbosity=0)

    def test_date_come_sul_sito(self):
        p = Programma.objects.get(slug="egitto")
        casi = {
            (date(2027, 10, 9), date(2027, 10, 16)): "9 – 16 ott 2027",
            (date(2027, 3, 26), date(2027, 4, 3)): "26 mar – 3 apr 2027",
            (date(2027, 12, 27), date(2028, 1, 5)): "27 dic 2027 – 5 gen 2028",
        }
        for (a, b), atteso in casi.items():
            self.assertEqual(Partenza(programma=p, inizio=a, fine=b).date_testo(), atteso)
        self.assertEqual(Partenza(programma=p, inizio=date(2027, 3, 26), fine=date(2027, 4, 3)).come_dizionario()["giorni"], 9)

    def test_pagine_per_il_sito(self):
        self.assertContains(self.client.get("/viaggi.js"), '"id":"algeri-tadrart"')
        self.assertContains(self.client.get("/viaggio/algeri-tadrart"), "Tutto deserto")
        self.assertEqual(len(self.client.get("/api/programmi.json").json()["programmi"]), 13)

    def test_non_pubblicato_e_partenze_passate(self):
        Programma.objects.filter(slug="oman").update(pubblicato=False)
        self.assertEqual(self.client.get("/viaggio/oman").status_code, 404)
        self.assertNotContains(self.client.get("/viaggi.js"), '"id":"oman"')
        p = Programma.objects.get(slug="egitto")
        p.partenze.all().update(inizio=date.today() - timedelta(days=10), fine=date.today() - timedelta(days=5))
        self.assertNotContains(self.client.get("/viaggi.js"), '"id":"egitto"')
