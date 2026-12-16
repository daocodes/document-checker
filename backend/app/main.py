"""FastAPI application factory.

Run from ``backend/``:

    uv run --locked --no-sync uvicorn app.main:create_app --factory --reload
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.accounting.routes import router as accounting_router
from app.config import APP_CONFIG
from app.documents.routes import router as documents_router
from app.pipeline import DocumentClassifier, GeneralLedgerClassifier, build_default_pipeline
from app.services.document_intelligence_service import DocumentIntelligenceService


def create_app() -> FastAPI:
    app = FastAPI(title="Invoice Review API", version="0.1.0")

    # Build the pipeline once at startup; every request reuses its clients.
    app.state.pipeline = build_default_pipeline(
        DocumentIntelligenceService(),
        DocumentClassifier(),
        GeneralLedgerClassifier(),
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[APP_CONFIG.allowed_origin],
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(documents_router)
    app.include_router(accounting_router)

    @app.get("/health", tags=["health"])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app
