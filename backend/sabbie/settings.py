"""Impostazioni del pannello Sabbie Arabe.

In locale funziona senza configurazione (SQLite e foto nella cartella media/).
Su Vercel legge tutto dalle variabili d'ambiente del progetto:
  SECRET_KEY              chiave segreta di Django (obbligatoria online)
  DATABASE_URL            database Postgres (lo imposta l'integrazione Neon)
  BLOB_STORE_ID (o BLOB_READ_WRITE_TOKEN)   archivio Vercel Blob per le foto, impostato collegando Blob
  SITO_URL                indirizzo del sito pubblico, es. https://sabbiearabe.vercel.app
  ADMIN_USERNAME / ADMIN_PASSWORD / ADMIN_EMAIL   primo utente, creato al deploy
"""
import os
from pathlib import Path

import dj_database_url

BASE_DIR = Path(__file__).resolve().parent.parent
SU_VERCEL = bool(os.environ.get("VERCEL"))

SECRET_KEY = os.environ.get("SECRET_KEY") or ("" if SU_VERCEL else "solo-per-sviluppo-locale")
if not SECRET_KEY:
    raise RuntimeError("Imposta la variabile SECRET_KEY nel progetto Vercel.")
DEBUG = not SU_VERCEL and os.environ.get("DEBUG", "1") == "1"

SITO_URL = os.environ.get("SITO_URL", "http://localhost:8090").rstrip("/")

# Il pannello si apre sia dal suo indirizzo sia da <sito>/admin: il vercel.json del sito
# gira /admin e /static al progetto del pannello, quindi i moduli arrivano anche dal dominio del sito.
DOMINI = {
    h.strip().lstrip(".").removeprefix("https://").removeprefix("http://").split("/")[0]
    for h in [
        SITO_URL,
        os.environ.get("VERCEL_URL", ""),
        os.environ.get("VERCEL_BRANCH_URL", ""),
        os.environ.get("VERCEL_PROJECT_PRODUCTION_URL", ""),
        *os.environ.get("ALLOWED_HOSTS", "").split(","),
    ]
    if h.strip()
} - {"localhost:8090"}
ALLOWED_HOSTS = ["localhost", "127.0.0.1", ".vercel.app", *DOMINI]
CSRF_TRUSTED_ORIGINS = [f"https://{d}" for d in sorted(DOMINI)]
if SU_VERCEL:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = True

INSTALLED_APPS = [
    "unfold",
    "unfold.contrib.forms",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "viaggi",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "viaggi.middleware.header_vercel",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "sabbie.urls"
WSGI_APPLICATION = "sabbie.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# Neon imposta DATABASE_URL (a volte anche POSTGRES_URL); in locale si usa SQLite
URL_DATABASE = os.environ.get("DATABASE_URL") or os.environ.get("POSTGRES_URL")
if SU_VERCEL and not URL_DATABASE:
    raise RuntimeError(
        "Manca il database: nel progetto Vercel apri Storage, crea un database Neon e collegalo "
        "al progetto (imposta DATABASE_URL), poi rifai il deploy."
    )
DATABASES = {
    "default": dj_database_url.parse(URL_DATABASE, conn_max_age=0, ssl_require=True)
    if URL_DATABASE
    else {"ENGINE": "django.db.backends.sqlite3", "NAME": BASE_DIR / "db.sqlite3"}
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 10}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
]

LANGUAGE_CODE = "it"
LOCALE_PATHS = [BASE_DIR / "locale"]  # voci di Unfold in italiano (strumenti/traduzioni.py)
TIME_ZONE = "Europe/Rome"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"  # su Vercel collectstatic parte da solo al deploy

# foto caricate dal pannello: Vercel Blob online, cartella media/ in locale
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"
STORAGES = {
    "default": {
        "BACKEND": "viaggi.storage.BlobStorage"
        if os.environ.get("BLOB_READ_WRITE_TOKEN") or os.environ.get("BLOB_STORE_ID")
        else "django.core.files.storage.FileSystemStorage"
    },
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}
DATA_UPLOAD_MAX_MEMORY_SIZE = 4 * 1024 * 1024  # le funzioni Vercel accettano richieste fino a 4,5 MB

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

UNFOLD = {
    "SITE_TITLE": "Sabbie Arabe",
    "SITE_HEADER": "Sabbie Arabe",
    "SITE_SUBHEADER": "Gestione viaggi",
    "SITE_URL": SITO_URL,
    "SITE_SYMBOL": "travel_explore",
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": True,
    "COLORS": {
        "primary": {
            "50": "#fbf4ee", "100": "#f6e6d8", "200": "#eccbb0", "300": "#e2ae87",
            "400": "#d99a6c", "500": "#d08a55", "600": "#b8733f", "700": "#975c32",
            "800": "#76482a", "900": "#5c3a23", "950": "#331f12",
        },
    },
    # link scritti per esteso: Vercel legge queste impostazioni al build senza avviare Django
    "SIDEBAR": {
        "show_search": False,
        "show_all_applications": False,
        "navigation": [
            {
                "title": "Sito",
                "items": [
                    {"title": "Viaggi", "icon": "luggage", "link": "/admin/viaggi/programma/"},
                ],
            },
            {
                "title": "Accesso",
                "items": [
                    {"title": "Utenti", "icon": "person", "link": "/admin/auth/user/"},
                ],
            },
        ],
    },
}
