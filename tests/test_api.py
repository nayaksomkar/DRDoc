from unittest.mock import MagicMock

from httpx import AsyncClient

from app.models.document import DocumentModel


class TestHealth:
    async def test_health_returns_ok(self, client: AsyncClient) -> None:
        resp = await client.get("/api/health")
        assert resp.status_code == 200
        assert resp.json() == {"status": "ok", "service": "DRDoc"}


class TestUploadDocument:
    async def test_upload_success(
        self, client: AsyncClient, mock_repository: MagicMock, sample_document: DocumentModel
    ) -> None:
        mock_repository.create.return_value = sample_document
        resp = await client.post(
            "/api/documents",
            files={"file": ("test.txt", b"hello world", "text/plain")},
            data={"title": "Test Doc", "description": "A test document"},
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["doc_id"] == sample_document.doc_id
        assert data["original_filename"] == "test.txt"
        assert data["title"] == "Test Doc"

    async def test_upload_invalid_extension(self, client: AsyncClient) -> None:
        resp = await client.post(
            "/api/documents",
            files={"file": ("test.exe", b"fake exe", "application/x-msdownload")},
        )
        assert resp.status_code == 400
        assert "extension" in resp.json()["detail"].lower()

    async def test_upload_no_extension(self, client: AsyncClient) -> None:
        resp = await client.post(
            "/api/documents",
            files={"file": ("noext", b"data", "application/octet-stream")},
        )
        assert resp.status_code == 400

    async def test_upload_too_large(self, client: AsyncClient, mock_repository: MagicMock) -> None:
        big_content = b"x" * (10 * 1024 * 1024 + 1)
        resp = await client.post(
            "/api/documents",
            files={"file": ("big.txt", big_content, "text/plain")},
        )
        assert resp.status_code == 413
        assert "exceeds" in resp.json()["detail"].lower()


class TestListDocuments:
    async def test_list_empty(self, client: AsyncClient, mock_repository: MagicMock) -> None:
        mock_repository.get_all.return_value = []
        resp = await client.get("/api/documents")
        assert resp.status_code == 200
        assert resp.json() == []

    async def test_list_with_documents(
        self, client: AsyncClient, mock_repository: MagicMock, sample_document: DocumentModel
    ) -> None:
        mock_repository.get_all.return_value = [sample_document]
        resp = await client.get("/api/documents")
        assert resp.status_code == 200
        assert len(resp.json()) == 1

    async def test_list_respects_pagination(
        self, client: AsyncClient, mock_repository: MagicMock
    ) -> None:
        mock_repository.get_all.return_value = []
        await client.get("/api/documents?skip=10&limit=5")
        mock_repository.get_all.assert_called_once_with(skip=10, limit=5)

    async def test_list_caps_limit(self, client: AsyncClient, mock_repository: MagicMock) -> None:
        mock_repository.get_all.return_value = []
        resp = await client.get("/api/documents?limit=200")
        assert resp.status_code == 422


class TestGetDocument:
    async def test_get_existing(
        self, client: AsyncClient, mock_repository: MagicMock, sample_document: DocumentModel
    ) -> None:
        mock_repository.get_by_id.return_value = sample_document
        resp = await client.get(f"/api/documents/{sample_document.doc_id}")
        assert resp.status_code == 200
        assert resp.json()["doc_id"] == sample_document.doc_id

    async def test_get_not_found(self, client: AsyncClient, mock_repository: MagicMock) -> None:
        mock_repository.get_by_id.return_value = None
        resp = await client.get("/api/documents/nonexistent-id")
        assert resp.status_code == 404


class TestDeleteDocument:
    async def test_delete_existing(
        self, client: AsyncClient, mock_repository: MagicMock, sample_document: DocumentModel
    ) -> None:
        mock_repository.get_by_id.return_value = sample_document
        mock_repository.delete.return_value = True
        resp = await client.delete(f"/api/documents/{sample_document.doc_id}")
        assert resp.status_code == 204

    async def test_delete_not_found(self, client: AsyncClient, mock_repository: MagicMock) -> None:
        mock_repository.get_by_id.return_value = None
        resp = await client.delete("/api/documents/nonexistent-id")
        assert resp.status_code == 404


class TestArgparse:
    def test_defaults(self) -> None:
        from app.main import build_settings, parse_args

        args = parse_args([])
        s = build_settings(args)
        assert s.HOST == "0.0.0.0"
        assert s.PORT == 8000

    def test_overrides(self) -> None:
        from app.main import build_settings, parse_args

        args = parse_args(
            ["--host", "127.0.0.1", "--port", "9090", "--mongo-uri", "mongodb://other:27017"]
        )
        s = build_settings(args)
        assert s.HOST == "127.0.0.1"
        assert s.PORT == 9090
        assert s.MONGO_URI == "mongodb://other:27017"

    def test_allowed_extensions_parsing(self) -> None:
        from app.main import build_settings, parse_args

        args = parse_args(["--allowed-extensions", "pdf,png,jpg"])
        s = build_settings(args)
        assert {"pdf", "png", "jpg"} == s.ALLOWED_EXTENSIONS

    def test_cors_origins_parsing(self) -> None:
        from app.main import build_settings, parse_args

        args = parse_args(["--cors-origins", "http://localhost:3000,https://app.com"])
        s = build_settings(args)
        assert s.CORS_ORIGINS == ["http://localhost:3000", "https://app.com"]
