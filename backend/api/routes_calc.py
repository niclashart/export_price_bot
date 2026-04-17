from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.db.connection import get_inventory_session, get_local_session
from backend.schemas import CalculateRequest, CalculateResponse
from backend.services.calculator import calculate

router = APIRouter(prefix="/api", tags=["calculation"])


@router.post("/calculate", response_model=CalculateResponse)
def calculate_price(
    request: CalculateRequest,
    inv_session: Session = Depends(get_inventory_session),
    local_session: Session = Depends(get_local_session),
):
    return calculate(request, inv_session, local_session)
