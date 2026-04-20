from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.db.connection import get_inventory_session, get_local_session
from backend.schemas import CalculateRequest, CalculateResponse, ShipmentQuoteResponse, ShipmentRequest
from backend.services.calculator import calculate, calculate_shipment

router = APIRouter(prefix="/api", tags=["calculation"])


@router.post("/calculate", response_model=CalculateResponse)
def calculate_price(
    request: CalculateRequest,
    inv_session: Session = Depends(get_inventory_session),
    local_session: Session = Depends(get_local_session),
):
    return calculate(request, inv_session, local_session)


@router.post("/quote", response_model=ShipmentQuoteResponse)
def quote_shipment(
    request: ShipmentRequest,
    local_session: Session = Depends(get_local_session),
):
    return calculate_shipment(request, local_session)
