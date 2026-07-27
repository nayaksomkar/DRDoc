# MongoDB connection lifecycle using Motor (async driver).
# connect_db / disconnect_db are called from the FastAPI lifespan.

from motor.motor_asyncio import AsyncIOMotorClient

_client: AsyncIOMotorClient | None = None
_db: AsyncIOMotorClient | None = None


async def connect_db(uri: str = "mongodb://localhost:27017", db_name: str = "drdoc") -> None:
    global _client, _db
    _client = AsyncIOMotorClient(uri)
    _db = _client[db_name]


async def disconnect_db() -> None:
    global _client, _db
    if _client is not None:
        _client.close()
        _client = None
        _db = None


def get_db() -> AsyncIOMotorClient:
    if _db is None:
        raise RuntimeError("Database not connected")
    return _db
