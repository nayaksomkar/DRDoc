from collections.abc import AsyncGenerator
from unittest.mock import AsyncMock, MagicMock

import pytest
from httpx import ASGITransport, AsyncClient

from app.config import Settings
from app.main import create_app
from app.models.document import DocumentModel
from app.repository.document_repository import DocumentRepository
from app.services.document_service import DocumentService
from app.storage.file_storage import FileStorage


@pytest.fixture
def test_settings() -> Settings:
    return Settings(
        MONGO_URI="mongodb://localhost:27017",
        MONGO_DB_NAME="drdoc_test",
        STORAGE_DIR="/tmp/drdoc_test",
        MAX_FILE_SIZE_BYTES=10 * 1024 * 1024,
        ALLOWED_EXTENSIONS={"pdf", "docx", "txt", "md"},
        CORS_ORIGINS=["*"],
        HOST="0.0.0.0",
        PORT=8000,
    )


@pytest.fixture
def mock_repository() -> MagicMock:
    repo = MagicMock(spec=DocumentRepository)
    repo.create = AsyncMock()
    repo.get_all = AsyncMock()
    repo.get_by_id = AsyncMock()
    repo.update = AsyncMock()
    repo.delete = AsyncMock()
    repo.count = AsyncMock()
    repo.get_by_filename = AsyncMock()
    return repo


@pytest.fixture
def mock_storage() -> MagicMock:
    storage = MagicMock(spec=FileStorage)
    storage.save = AsyncMock(return_value="/tmp/drdoc_test/test.txt")
    storage.delete = AsyncMock()
    storage.get_path = AsyncMock(return_value="/tmp/drdoc_test/test.txt")
    return storage


@pytest.fixture
def sample_document() -> DocumentModel:
    return DocumentModel(
        doc_id="550e8400-e29b-41d4-a716-446655440000",
        filename="550e8400-e29b-41d4-a716-446655440000.txt",
        original_filename="test.txt",
        file_path="/tmp/drdoc_test/550e8400-e29b-41d4-a716-446655440000.txt",
        file_size=100,
        file_extension="txt",
        mime_type="text/plain",
        title="Test Doc",
        description="A test document",
    )


@pytest.fixture
async def client(
    mock_repository: MagicMock,
    mock_storage: MagicMock,
    test_settings: Settings,
) -> AsyncGenerator[AsyncClient, None]:
    service = DocumentService(mock_repository, mock_storage, test_settings)

    app = create_app(test_settings)
    app.state.docs_service = service
    app.state.docs_settings = test_settings

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac
