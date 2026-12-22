# sentinel-osint

Piattaforma OSINT per l'analisi del digital footprint: raccolta evidenze multi-provider, verifica rule-based, grafo delle relazioni e report di intelligence AI.

## Architettura

| Servizio   | Immagine / Build            | Ruolo                                      | Porta host              |
|------------|-----------------------------|--------------------------------------------|--------------------------|
| `postgres` | `postgres:17-alpine`        | Database                                   | `127.0.0.1:5432`         |
| `migrate`  | `./backend`                 | One-shot: `alembic upgrade head` a ogni up | —                        |
| `api`      | `./backend`                 | FastAPI + uvicorn, porta interna `8000`    | non esposta (solo nginx) |
| `web`      | `./frontend` (build + nginx)| UI React, proxy `/api/*` e `/ready` → api  | `${SENTINEL_PORT}` (8080)|

Ordine di avvio: `postgres` (healthy) → `migrate` (completato) → `api` (healthy su `/ready`) → `web`.

## Avvio

```sh
python3 ops/init_env.py     # genera .env con POSTGRES_PASSWORD, JWT_SECRET, SENTINEL_PORT
docker compose up --build -d
```

Per il deploy con file dedicato:

```sh
python3 ops/init_env.py .env.deploy
docker compose --env-file .env.deploy up --build -d
```

### Variabili d'ambiente

| Variabile            | Usata da      | Note                                        |
|----------------------|---------------|---------------------------------------------|
| `POSTGRES_PASSWORD`  | postgres, api | Richiesta. Preservata da `init_env.py`      |
| `JWT_SECRET`         | api           | Richiesta, min 64 caratteri esadecimali     |
| `SENTINEL_PORT`      | web           | Porta pubblica della UI, default `8080`     |
| `DATABASE_URL`       | api, migrate  | Impostata dal compose, non nel `.env`       |

## Login e gestione utenti

Non esiste registrazione: gli account si creano via CLI nel container `api`:

```sh
docker compose exec api python -m scripts.create_user <username> [--role analyst|viewer]
```

La password (16–128 caratteri) viene richiesta interattivamente. Ruoli:

- `analyst` — può lanciare analisi e generare report AI (default)
- `viewer` — sola lettura su analisi, grafi e report

Accesso: apri `http://localhost:8080` e fai login con username/password.
Esiste un account di test: `testadmin` / `testpassword123456`.

## API

Base URL: `http://localhost:8080/api/v1` (in locale diretto: `http://127.0.0.1:8000/api/v1`).
Autenticazione: JWT HS256 in `Authorization: Bearer <token>`, durata 15 minuti.

```sh
curl -X POST http://localhost:8080/api/v1/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"username":"testadmin","password":"testpassword123456"}'
```

| Endpoint                                        | Metodo | Accesso | Descrizione                        |
|-------------------------------------------------|--------|---------|-------------------------------------|
| `/auth/login`                                   | POST   | pubblico| Login → `{access_token}`           |
| `/auth/me`                                      | GET    | utente  | Profilo corrente                    |
| `/auth/logout`                                  | POST   | utente  | Revoca sessione (204)               |
| `/platforms`                                    | GET    | pubblico| Piattaforme OSINT supportate        |
| `/providers`                                    | GET    | pubblico| Provider di raccolta dati           |
| `/search/`                                      | POST   | analyst | Nuova analisi di un username        |
| `/analyses/`                                    | GET    | utente  | Storico delle proprie analisi       |
| `/analyses/{id}`                                | GET    | utente  | Dettaglio analisi                   |
| `/graph/{id}`                                   | GET    | utente  | Grafo delle relazioni dell'analisi  |
| `/intelligence/analyses/{id}`                   | POST   | analyst | Genera report AI (201)              |
| `/intelligence/reports/{id}`                    | GET    | utente  | Recupera report AI                  |

Endpoint infrastrutturali (fuori da `/api/v1`): `GET /` stato, `GET /health` liveness, `GET /ready` readiness con verifica DB.

## Sviluppo locale

Solo Postgres in Docker, backend e frontend sull'host:

```sh
docker compose up -d postgres

cd backend && uvicorn app.main:app --reload   # richiede DATABASE_URL e JWT_SECRET in backend/.env
cd frontend && npm run dev                     # vite proxy /api -> 127.0.0.1:8000
```

Test backend: `cd backend && pytest`. La suite gira su SQLite in-memory; `test_persistence.py` viene skippato senza `TEST_DATABASE_URL` (es. `postgresql+asyncpg://sentinel:pwd@127.0.0.1:5432/sentinel_test`).

## Operazioni

```sh
docker compose ps              # stato servizi e healthcheck
docker compose logs -f api     # log live
docker compose up -d --build   # rebuild dopo modifiche al codice
docker compose down            # stop (dati preservati nel volume)
docker compose down -v         # stop + cancellazione database
```

Le migration Alembic vengono eseguite automaticamente dal servizio `migrate` a ogni `up`; per lanciarle manualmente: `docker compose exec api alembic upgrade head`.
