# Configuration: reads from .env file or environment variables.
# CLI args in main.py override these at runtime via build_settings().

from pydantic import ConfigDict
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    model_config = ConfigDict(env_file=".env")

    MONGO_URI: str = "mongodb://localhost:27017"
    MONGO_DB_NAME: str = "drdoc"
    STORAGE_DIR: str = "/app/storage"
    MAX_FILE_SIZE_BYTES: int = 10 * 1024 * 1024
    ALLOWED_EXTENSIONS: set[str] = {"pdf", "docx", "txt", "md"}
    CORS_ORIGINS: list[str] = ["*"]
    HOST: str = "0.0.0.0"
    PORT: int = 8000
