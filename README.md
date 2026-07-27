# DRDoc

Document management web service — FastAPI + MongoDB. Upload, list, get, delete PDF/DOCX/TXT/MD files.

## Prerequisites

- Python 3.11+, MongoDB running (local or remote)
- [uv](https://docs.astral.sh/uv/) — `pip install uv` or `curl -LsSf https://astral.sh/uv/install.sh | sh`

## Quick start

```bash
# 1. Install dependencies (reads pyproject.toml)
uv sync

# 2. Start the server with default settings
uv run python -m app.main
```

The service is now running at `http://localhost:8000`.

```bash
# Upload a file
curl -X POST http://localhost:8000/api/documents \
  -F "file=@./myfile.pdf" \
  -F "title=My Document"

# List documents
curl http://localhost:8000/api/documents

# Health check
curl http://localhost:8000/api/health
```

## CLI (argparse)

All server settings can be passed as command-line arguments. Every flag also
works as an environment variable (e.g. `MONGO_URI`, `HOST`, `PORT`).

### Usage

```
drdoc [-h] [-H HOST] [-p PORT] [-m MONGO_URI] [-d DB_NAME]
      [-s STORAGE_DIR] [--max-size MAX_SIZE]
      [--allowed-extensions ALLOWED_EXTENSIONS]
      [--cors-origins CORS_ORIGINS]
```

### Examples

```bash
# Custom host and port
uv run python -m app.main --host 127.0.0.1 --port 9000

# Connect to a remote MongoDB
uv run python -m app.main --mongo-uri mongodb://192.168.1.50:27017

# Custom storage directory and larger file limit (50 MB)
uv run python -m app.main \
  --storage-dir /data/drdoc \
  --max-size 52428800

# Allow only PNG and PDF uploads
uv run python -m app.main --allowed-extensions png,pdf

# Restrict CORS to a specific frontend origin
uv run python -m app.main --cors-origins http://localhost:5173

# Everything at once
uv run python -m app.main \
  -H 0.0.0.0 \
  -p 8080 \
  -m mongodb://mongodb:27017 \
  -d myapp \
  -s /mnt/storage \
  --max-size 20971520 \
  --allowed-extensions pdf,docx \
  --cors-origins https://myapp.com
```

### Reference

| Arg | Env var | Default | Description |
|-----|---------|---------|-------------|
| `--host` / `-H` | `HOST` | `0.0.0.0` | Bind address |
| `--port` / `-p` | `PORT` | `8000` | Bind port |
| `--mongo-uri` / `-m` | `MONGO_URI` | `mongodb://localhost:27017` | MongoDB URI |
| `--db-name` / `-d` | `MONGO_DB_NAME` | `drdoc` | Database name |
| `--storage-dir` / `-s` | `STORAGE_DIR` | `/app/storage` | File storage path |
| `--max-size` | `MAX_FILE_SIZE_BYTES` | `10485760` | Max upload (bytes) |
| `--allowed-extensions` | `ALLOWED_EXTENSIONS` | `pdf,docx,txt,md` | Allowed file types |
| `--cors-origins` | `CORS_ORIGINS` | `*` | CORS origins |

## API

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/documents` | Upload a document |
| GET | `/api/documents` | List documents (supports `?skip=` & `?limit=`) |
| GET | `/api/documents/{id}` | Get a document by ID |
| DELETE | `/api/documents/{id}` | Delete a document |
| GET | `/api/health` | Health check |

## Docker

```bash
# Build
docker build -t drdoc .

# Run (pass CLI args after the image name)
docker run -p 8000:8000 -v $(pwd)/storage:/app/storage \
  -e MONGO_URI=mongodb://host.docker.internal:27017 drdoc \
  --host 0.0.0.0 --port 8000
```

## Development

```bash
# Run tests
uv run pytest tests/ -v

# Lint and format
uv run ruff check app/ tests/
uv run ruff format app/ tests/
```

## Project structure

```
app/
  main.py        — Entry point (argparse, asyncio, app factory)
  config.py      — Settings from env vars (CLI overrides in main.py)
  database.py    — MongoDB connection via Motor
  logging.py     — Structured logging
  api/           — Route handlers
  models/        — Domain model (DocumentModel)
  schemas/       — Pydantic request/response schemas
  services/      — Business logic / validation
  repository/    — MongoDB data-access layer
  storage/       — Local filesystem I/O
tests/
  test_api.py    — 17 tests (API + argparse)
```

The service is now running at `http://localhost:8000`.

### Try it

```bash
# Upload a file
curl -X POST http://localhost:8000/api/documents \
  -F "file=@./myfile.pdf" \
  -F "title=My Document"

# List documents
curl http://localhost:8000/api/documents

# Health check
curl http://localhost:8000/api/health
```

## CLI

```
drdoc [-h] [-H HOST] [-p PORT] [-m MONGO_URI] [-d DB_NAME]
      [-s STORAGE_DIR] [--max-size MAX_SIZE]
      [--allowed-extensions ALLOWED_EXTENSIONS]
      [--cors-origins CORS_ORIGINS]
```

| Arg | Default | Description |
|-----|---------|-------------|
| `--host` / `-H` | `0.0.0.0` | Bind address |
| `--port` / `-p` | `8000` | Bind port |
| `--mongo-uri` / `-m` | `mongodb://localhost:27017` | MongoDB URI |
| `--db-name` / `-d` | `drdoc` | Database name |
| `--storage-dir` / `-s` | `/app/storage` | File storage path |
| `--max-size` | `10485760` | Max upload (bytes) |
| `--allowed-extensions` | `pdf,docx,txt,md` | Allowed file types |
| `--cors-origins` | `*` | CORS origins |

All flags also work as env vars (e.g. `MONGO_URI`, `HOST`, `PORT`).

## API

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/documents` | Upload a document |
| GET | `/api/documents` | List documents |
| GET | `/api/documents/{id}` | Get a document |
| DELETE | `/api/documents/{id}` | Delete a document |
| GET | `/api/health` | Health check |

## Docker

```bash
# Build
docker build -t drdoc .

# Run (pass CLI args after the image name)
docker run -p 8000:8000 -v $(pwd)/storage:/app/storage \
  -e MONGO_URI=mongodb://host.docker.internal:27017 drdoc \
  --host 0.0.0.0 --port 8000
```

## Development

```bash
# Run tests
uv run pytest tests/ -v

# Lint and format
uv run ruff check app/ tests/
uv run ruff format app/ tests/
```

## Project structure

```
app/
  main.py        — Entry point, argparse, app factory
  config.py      — Settings (env vars + CLI overrides)
  database.py    — MongoDB connection
  logging.py     — Structured logging
  api/           — Route handlers
  models/        — Domain models
  schemas/       — Pydantic schemas
  services/      — Business logic
  repository/    — Data access
  storage/       — File I/O
tests/
  test_api.py    — 17 tests (API + argparse)
```
