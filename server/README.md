# Server centrale

Servizio Django previsto per mantenere il catalogo SQLite su un volume persistente locale e conservare le miniature su un volume privato. L'API applica i permessi per area a risultati, conteggi e singole anteprime. Utenti e gruppi locali si gestiscono tramite il pannello admin. Ogni indicizzatore usa una propria credenziale di servizio.

## Stato

Il progetto Django è inizializzato con pannello admin, migrazioni, SQLite in modalità WAL e un endpoint di salute. Utenti per area, API di import e anteprime sono ancora da implementare.

## Avvio locale

Serve Python 3.12 o successivo.

```bash
cd server
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python manage.py migrate
.venv/bin/python manage.py createsuperuser
.venv/bin/python manage.py runserver
```

`manage.py` usa per default `config.settings.dev`. Il database è `server/data/db.sqlite3` (cartella ignorata da git); si può spostare con `LAMPOFIND_DB_PATH`. Il pannello admin è su <http://127.0.0.1:8000/admin/> e la sonda di salute su <http://127.0.0.1:8000/health/>.

## Migrazioni

```bash
.venv/bin/python manage.py makemigrations          # dopo aver modificato i modelli
.venv/bin/python manage.py makemigrations --check --dry-run   # fallisce se ne mancano
.venv/bin/python manage.py migrate                 # applica al database configurato
```

Le migrazioni vanno versionate insieme al codice dei modelli.

## Configurazione

Le impostazioni sono in `config/settings/`: `base.py` (comuni), `dev.py` (sviluppo) e `prod.py` (produzione). La produzione non ha valori di default: se manca una variabile obbligatoria l'avvio fallisce.

| Variabile | Obbligatoria | Significato |
| --- | --- | --- |
| `DJANGO_SETTINGS_MODULE` | in produzione | `config.settings.prod` (`wsgi.py` e `asgi.py` lo usano già come default). |
| `LAMPOFIND_SECRET_KEY` | in produzione | Chiave segreta di Django. |
| `LAMPOFIND_ALLOWED_HOSTS` | in produzione | Host consentiti, separati da virgola. |
| `LAMPOFIND_DB_PATH` | in produzione | Percorso assoluto del file SQLite; la cartella deve esistere ed essere su un volume persistente. In sviluppo è facoltativa. |
| `LAMPOFIND_HTTPS` | no | `true` (default) attiva redirect HTTPS, cookie sicuri e HSTS; `false` per un'installazione solo HTTP. |
| `LAMPOFIND_BEHIND_PROXY` | no | `true` se un reverse proxy TLS imposta `X-Forwarded-Proto`. |
| `LAMPOFIND_STATIC_ROOT` | no | Destinazione di `collectstatic` (i file statici dell'admin vanno serviti dal reverse proxy). |

Esempio di controllo per la produzione:

```bash
export DJANGO_SETTINGS_MODULE=config.settings.prod
export LAMPOFIND_SECRET_KEY='...' LAMPOFIND_ALLOWED_HOSTS=lampofind.example.org LAMPOFIND_DB_PATH=/var/lib/lampofind/db.sqlite3
.venv/bin/python manage.py check --deploy
```

L'unico avviso residuo è `security.W021` (HSTS preload), scelta voluta: il preload è irreversibile e va attivato solo consapevolmente.

## SQLite

Il database è un file locale che non va messo su condivisioni di rete. Ogni connessione applica:

- `journal_mode=WAL`: i lettori non bloccano lo scrittore; accanto al file compaiono `-wal` e `-shm`, da conservare insieme al database (backup con `sqlite3 db.sqlite3 ".backup copia.sqlite3"`);
- `synchronous=NORMAL` e `busy_timeout` di 20 secondi;
- transazioni `IMMEDIATE`, per evitare errori di lock a metà transazione. Gli import devono scrivere a lotti piccoli, ciascuno in una propria `transaction.atomic()`, senza tenere aperta la transazione durante letture lente o chiamate di rete.

## Endpoint di salute

`GET /health/` risponde `{"status": "ok"}` con 200 se il database risponde, `{"status": "error"}` con 503 altrimenti. Non richiede autenticazione e non espone dettagli interni.

## Test e formattazione

```bash
.venv/bin/python manage.py test
.venv/bin/black --check .
```

I test usano un file SQLite (`test_db.sqlite3` accanto al database, rimosso a fine esecuzione) per verificare anche il WAL. `djlint` è tra le dipendenze di sviluppo per i futuri template (`djlint --check <cartella>`).
