from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from backend.config import settings
from backend.db.connection import get_local_session
from backend.schemas import ImportResult
from backend.services.importer import import_prices

router = APIRouter(prefix="/api/import", tags=["import"])


@router.post("/prices", response_model=ImportResult)
async def upload_prices(
    file: UploadFile = File(...),
    carrier_name: str | None = None,
    session: Session = Depends(get_local_session),
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="Kein Dateiname")

    content = await file.read()
    if len(content) > settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Datei zu groß")

    result = import_prices(session, content, file.filename, carrier_name)
    if result.errors and result.rows_imported == 0:
        raise HTTPException(status_code=400, detail=result.errors)
    return result
