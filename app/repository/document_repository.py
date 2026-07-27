# MongoDB data-access layer. Every method is async (Motor driver).
# Converts between MongoDB dicts and DocumentModel domain objects.

from datetime import datetime

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.models.document import DocumentModel


class DocumentRepository:
    def __init__(self, db: AsyncIOMotorDatabase):
        self._collection = db["documents"]

    async def create(self, doc: DocumentModel) -> DocumentModel:
        await self._collection.insert_one(doc.to_dict())
        return doc

    async def get_all(self, skip: int = 0, limit: int = 50) -> list[DocumentModel]:
        cursor = self._collection.find().skip(skip).limit(limit).sort("created_at", -1)
        return [DocumentModel.from_dict(r) async for r in cursor]

    async def get_by_id(self, doc_id: str) -> DocumentModel | None:
        record = await self._collection.find_one({"_id": doc_id})
        return DocumentModel.from_dict(record) if record else None

    async def get_by_filename(self, filename: str) -> DocumentModel | None:
        record = await self._collection.find_one({"filename": filename})
        return DocumentModel.from_dict(record) if record else None

    async def update(self, doc_id: str, updates: dict) -> DocumentModel | None:
        updates["updated_at"] = datetime.utcnow()
        result = await self._collection.update_one({"_id": doc_id}, {"$set": updates})
        if result.matched_count == 0:
            return None
        updated = await self._collection.find_one({"_id": doc_id})
        return DocumentModel.from_dict(updated) if updated else None

    async def delete(self, doc_id: str) -> bool:
        result = await self._collection.delete_one({"_id": doc_id})
        return result.deleted_count > 0

    async def count(self) -> int:
        return await self._collection.count_documents({})
