# Entry point: parses CLI args (argparse), builds settings, wires up services,
# and starts the asyncio event loop. Supports env-var fallback for every flag.

import argparse
import asyncio
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.endpoints import create_router
from app.config import Settings
from app.database import connect_db, disconnect_db, get_db
from app.logging import setup_logging
from app.repository.document_repository import DocumentRepository
from app.services.document_service import DocumentService
from app.storage.file_storage import FileStorage

logger = setup_logging(__name__)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    # CLI args override env vars, which override defaults.
    # Pass None to read from sys.argv (default argparse behaviour).
    parser = argparse.ArgumentParser(
        prog="drdoc",
        description="DRDoc — Document management web service",
    )
    parser.add_argument("--host", "-H", default=None, help="Bind host (default: 0.0.0.0)")
    parser.add_argument("--port", "-p", type=int, default=None, help="Bind port (default: 8000)")
    parser.add_argument("--mongo-uri", "-m", default=None, help="MongoDB connection URI")
    parser.add_argument("--db-name", "-d", default=None, help="MongoDB database name")
    parser.add_argument("--storage-dir", "-s", default=None, help="File storage directory")
    parser.add_argument("--max-size", type=int, default=None, help="Max upload size in bytes")
    parser.add_argument(
        "--allowed-extensions",
        default=None,
        help="Comma-separated allowed file extensions",
    )
    parser.add_argument("--cors-origins", default=None, help="Comma-separated CORS origins")
    return parser.parse_args(argv)


def build_settings(cli_args: argparse.Namespace) -> Settings:
    # Maps argparse Namespace → Settings constructor kwargs.
    # None means "not provided" → pydantic-settings falls back to env / default.
    overrides = {}
    if cli_args.host is not None:
        overrides["HOST"] = cli_args.host
    if cli_args.port is not None:
        overrides["PORT"] = cli_args.port
    if cli_args.mongo_uri is not None:
        overrides["MONGO_URI"] = cli_args.mongo_uri
    if cli_args.db_name is not None:
        overrides["MONGO_DB_NAME"] = cli_args.db_name
    if cli_args.storage_dir is not None:
        overrides["STORAGE_DIR"] = cli_args.storage_dir
    if cli_args.max_size is not None:
        overrides["MAX_FILE_SIZE_BYTES"] = cli_args.max_size
    if cli_args.allowed_extensions is not None:
        overrides["ALLOWED_EXTENSIONS"] = set(cli_args.allowed_extensions.split(","))
    if cli_args.cors_origins is not None:
        overrides["CORS_ORIGINS"] = cli_args.cors_origins.split(",")
    return Settings(**overrides)


def create_app(settings: Settings | None = None) -> FastAPI:
    # Builds the FastAPI application: CORS, exception handler, routes, lifespan.
    if settings is None:
        settings = Settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
        # Startup: connect to MongoDB, wire up repository → service → storage.
        logger.info("Starting DRDoc service")
        await connect_db(settings.MONGO_URI, settings.MONGO_DB_NAME)
        db = get_db()
        repository = DocumentRepository(db)
        storage = FileStorage(settings.STORAGE_DIR)
        service = DocumentService(repository, storage, settings)
        app.state.docs_service = service
        app.state.docs_settings = settings
        yield
        # Shutdown: close the MongoDB connection gracefully.
        logger.info("Shutting down DRDoc service")
        await disconnect_db()

    app = FastAPI(title="DRDoc", version="0.1.0", lifespan=lifespan)

    # ponytail: allow all origins; tighten to specific origins for production.
    if settings.CORS_ORIGINS:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=settings.CORS_ORIGINS,
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    # Logs any unhandled exception with request context, then re-raises.
    @app.exception_handler(Exception)
    async def global_exception_handler(request, exc):
        logger.exception("Unhandled exception on %s %s", request.method, request.url.path)
        raise exc

    app.include_router(create_router(), prefix="/api")
    return app


def main(argv: list[str] | None = None) -> None:
    # Parse CLI → build settings → create app → run event loop.
    args = parse_args(argv)
    settings = build_settings(args)
    app = create_app(settings)

    import uvicorn

    # log_config=None avoids duplicating logs (our logging.py handles it).
    config = uvicorn.Config(app, host=settings.HOST, port=settings.PORT, log_config=None)
    server = uvicorn.Server(config)
    asyncio.run(server.serve())


if __name__ == "__main__":
    main()
