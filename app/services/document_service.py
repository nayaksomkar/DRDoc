# Business-logic layer: validates files, orchestrates storage + DB persistence.

import uuid
from datetime import datetime

from fastapi import HTTPException, UploadFile

from app.config import Settings
from app.models.document import DocumentModel
from app.repository.document_repository import DocumentRepository
from app.storage.file_storage import FileStorage


class DocumentService:
    def __init__(self, repository: DocumentRepository, storage: FileStorage, settings: Settings):
        self._repository = repository
        self._storage = storage
        self._settings = settings

    def _validate_extension(self, filename: str) -> str:
        # Reject files without an extension or with a disallowed extension.
        if "." not in filename:
            raise HTTPException(status_code=400, detail="File has no extension")
        ext = filename.rsplit(".", 1)[1].lower()
        if ext not in self._settings.ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"File extension '.{ext}' is not allowed. "
                f"Allowed extensions: {', '.join(sorted(self._settings.ALLOWED_EXTENSIONS))}",
            )
        return ext

    def _validate_size(self, file_size: int) -> None:
        # Reject files larger than the configured maximum.
        if file_size > self._settings.MAX_FILE_SIZE_BYTES:
            raise HTTPException(
                status_code=413,
                detail=f"File size {file_size} bytes exceeds the maximum allowed "
                f"{self._settings.MAX_FILE_SIZE_BYTES} bytes",
            )

    async def upload_document(
        self, file: UploadFile, title: str | None = None, description: str | None = None
    ) -> DocumentModel:
        # Validates, saves to disk, writes metadata to MongoDB, returns the record.
        ext = self._validate_extension(file.filename)
        content = await file.read()
        self._validate_size(len(content))

        doc_id = str(uuid.uuid4())
        storage_filename = f"{doc_id}.{ext}"
        file_path = await self._storage.save(storage_filename, content)

        document = DocumentModel(
            doc_id=doc_id,
            filename=storage_filename,
            original_filename=file.filename,
            file_path=file_path,
            file_size=len(content),
            file_extension=ext,
            mime_type=file.content_type or "application/octet-stream",
            title=title,
            description=description,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        return await self._repository.create(document)

    async def list_documents(self, skip: int = 0, limit: int = 50) -> list[DocumentModel]:
        return await self._repository.get_all(skip=skip, limit=limit)

    async def get_document(self, doc_id: str) -> DocumentModel:
        document = await self._repository.get_by_id(doc_id)
        if document is None:
            raise HTTPException(status_code=404, detail=f"Document with id '{doc_id}' not found")
        return document

    async def delete_document(self, doc_id: str) -> None:
        # Removes file from disk and metadata from MongoDB.
        document = await self._repository.get_by_id(doc_id)
        if document is None:
            raise HTTPException(status_code=404, detail=f"Document with id '{doc_id}' not found")
        await self._storage.delete(document.filename)
        await self._repository.delete(doc_id)
