"""HTTP layer for accounting: expose the fixed general-ledger catalog."""

from fastapi import APIRouter
from pydantic import BaseModel

from app.pipeline import GL_CATALOG

router = APIRouter(prefix="/api/accounting", tags=["accounting"])


class GLAccountResponse(BaseModel):
    code: str
    name: str
    description: str


@router.get("/gl-accounts", response_model=list[GLAccountResponse])
def list_gl_accounts() -> list[GLAccountResponse]:
    """The 10 general-ledger accounts the pipeline can suggest."""
    return [
        GLAccountResponse(code=a.code, name=a.name, description=a.description)
        for a in GL_CATALOG
    ]
