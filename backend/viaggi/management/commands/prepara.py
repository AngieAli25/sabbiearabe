"""Eseguito a ogni deploy su Vercel (vedi pyproject.toml): database, primo utente, primi viaggi."""
import os

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Migrazioni, utente amministratore da variabili d'ambiente e primo caricamento dei viaggi"

    def handle(self, **_):
        call_command("migrate", interactive=False)
        nome, password = os.environ.get("ADMIN_USERNAME"), os.environ.get("ADMIN_PASSWORD")
        if nome and password:
            User = get_user_model()
            if not User.objects.filter(username=nome).exists():
                User.objects.create_superuser(nome, os.environ.get("ADMIN_EMAIL", ""), password)
                self.stdout.write(f"creato l'utente {nome}")
        call_command("importa_viaggi", se_vuoto=True)
