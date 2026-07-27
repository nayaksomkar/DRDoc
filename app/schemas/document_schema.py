# Pydantic schemas for request validation and API response serialisation.
# DocumentResponseSchema uses from_attributes=True so it can validate
# a DocumentModel (domain object) directly.

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DocumentCreateSchema(BaseModel):
    title: str | None = Field(default=None, max_length=255)
    description: str | None = Field(default=None, max_length=1000)


class DocumentResponseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    doc_id: str
    filename: str
    original_filename: str
    file_path: str
    file_size: int
    file_extension: str
    mime_type: str
    title: str | None = None
    description: str | None = None
    created_at: datetime
    updated_at: datetime


class DocumentListSchema(BaseModel):
    documents: list[DocumentResponseSchema]
    total: int
