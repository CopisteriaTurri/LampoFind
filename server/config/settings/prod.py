"""Impostazioni di produzione: tutto arriva da variabili d'ambiente, niente default.

Variabili obbligatorie (l'avvio fallisce se mancano):
  LAMPOFIND_SECRET_KEY     chiave segreta di Django
  LAMPOFIND_ALLOWED_HOSTS  host consentiti, separati da virgola
  LAMPOFIND_DB_PATH        percorso assoluto del file SQLite su storage persistente

Variabili facoltative:
  LAMPOFIND_HTTPS          «true» (default) o «false»: cookie sicuri, redirect e HSTS
  LAMPOFIND_BEHIND_PROXY   «true» se un reverse proxy TLS imposta X-Forwarded-Proto
  LAMPOFIND_STATIC_ROOT    cartella dei file statici raccolti con collectstatic
"""

import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

from .base import *  # noqa: F403
from .base import BASE_DIR, sqlite_database


def _required(name):
    value = os.environ.get(name, "").strip()
    if not value:
        raise ImproperlyConfigured(
            f"Variabile d'ambiente obbligatoria mancante: {name}"
        )
    return value


def _flag(name, default):
    return os.environ.get(name, str(default)).strip().lower() in (
        "1",
        "true",
        "yes",
        "on",
    )


DEBUG = False
SECRET_KEY = _required("LAMPOFIND_SECRET_KEY")
ALLOWED_HOSTS = [
    h.strip() for h in _required("LAMPOFIND_ALLOWED_HOSTS").split(",") if h.strip()
]

_db_path = Path(_required("LAMPOFIND_DB_PATH"))
if not _db_path.is_absolute():
    raise ImproperlyConfigured("LAMPOFIND_DB_PATH deve essere un percorso assoluto")
if not _db_path.parent.is_dir():
    raise ImproperlyConfigured(
        f"La cartella del database non esiste: {_db_path.parent}"
    )
DATABASES = {"default": sqlite_database(_db_path)}

STATIC_ROOT = Path(os.environ.get("LAMPOFIND_STATIC_ROOT", BASE_DIR / "staticfiles"))

if _flag("LAMPOFIND_BEHIND_PROXY", False):
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

if _flag("LAMPOFIND_HTTPS", True):
    SECURE_SSL_REDIRECT = True
    # La sonda di salute deve rispondere anche su HTTP semplice.
    SECURE_REDIRECT_EXEMPT = [r"^health/$"]
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 3600
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = False
