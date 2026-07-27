# Domain model for a stored document.
# to_dict() serialises for MongoDB; from_dict() reconstructs from a DB record.

from datetime import datetime


class DocumentModel:
    def __init__(
        self,
        doc_id: str,
        filename: str,
        original_filename: str,
        file_path: str,
        file_size: int,
        file_extension: str,
        mime_type: str,
        title: str | None = None,
        description: str | None = None,
        created_at: datetime | None = None,
        updated_at: datetime | None = None,
    ):
        self.doc_id = doc_id
        self.filename = filename
        self.original_filename = original_filename
        self.file_path = file_path
        self.file_size = file_size
        self.file_extension = file_extension
        self.mime_type = mime_type
        self.title = title
        self.description = description
        self.created_at = created_at or datetime.utcnow()
        self.updated_at = updated_at or datetime.utcnow()

    def to_dict(self) -> dict:
        return {
            "_id": self.doc_id,
            "filename": self.filename,
            "original_filename": self.original_filename,
            "file_path": self.file_path,
            "file_size": self.file_size,
            "file_extension": self.file_extension,
            "mime_type": self.mime_type,
            "title": self.title,
            "description": self.description,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "DocumentModel":
        return cls(
            doc_id=data["_id"],
            filename=data["filename"],
            original_filename=data["original_filename"],
            file_path=data["file_path"],
            file_size=data["file_size"],
            file_extension=data["file_extension"],
            mime_type=data["mime_type"],
            title=data.get("title"),
            description=data.get("description"),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at"),
        )
