"""Impostazioni di sviluppo locale: valori di comodo, mai da usare in produzione."""

import os
from pathlib import Path

from .base import *  # noqa: F403
from .base import BASE_DIR, sqlite_database

DEBUG = True
SECRET_KEY = "lampofind-dev-only-insecure-key"
ALLOWED_HOSTS = ["localhost", "127.0.0.1", "[::1]"]

# Il database vive in server/data/ (ignorato da git) salvo diversa indicazione.
_db_path = Path(os.environ.get("LAMPOFIND_DB_PATH", BASE_DIR / "data" / "db.sqlite3"))
_db_path.parent.mkdir(parents=True, exist_ok=True)
DATABASES = {"default": sqlite_database(_db_path)}
