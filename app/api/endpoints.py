# FastAPI route definitions. Each handler pulls the service from app state
# and delegates to the business-logic layer.

from fastapi import APIRouter, File, Form, Query, Request, UploadFile

from app.schemas.document_schema import DocumentResponseSchema


def create_router() -> APIRouter:
    router = APIRouter()

    @router.post("/documents", status_code=201, response_model=DocumentResponseSchema)
    async def upload_document(
        request: Request,
        file: UploadFile = File(...),  # noqa: B008 — FastAPI dependency, not a function call
        title: str | None = Form(default=None),
        description: str | None = Form(default=None),
    ) -> DocumentResponseSchema:
        service = request.app.state.docs_service
        document = await service.upload_document(file, title=title, description=description)
        return DocumentResponseSchema.model_validate(document)

    @router.get("/documents", response_model=list[DocumentResponseSchema])
    async def list_documents(
        request: Request,
        skip: int = Query(default=0, ge=0),
        limit: int = Query(default=50, ge=1, le=100),
    ) -> list[DocumentResponseSchema]:
        service = request.app.state.docs_service
        documents = await service.list_documents(skip=skip, limit=limit)
        return [DocumentResponseSchema.model_validate(doc) for doc in documents]

    @router.get("/documents/{doc_id}", response_model=DocumentResponseSchema)
    async def get_document(
        request: Request,
        doc_id: str,
    ) -> DocumentResponseSchema:
        service = request.app.state.docs_service
        document = await service.get_document(doc_id)
        return DocumentResponseSchema.model_validate(document)

    @router.delete("/documents/{doc_id}", status_code=204)
    async def delete_document(
        request: Request,
        doc_id: str,
    ) -> None:
        service = request.app.state.docs_service
        await service.delete_document(doc_id)

    @router.get("/health")
    async def health_check() -> dict:
        return {"status": "ok", "service": "DRDoc"}

    return router
