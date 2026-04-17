from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.db.connection import get_local_session
from backend.db.models_local import CalculationResult, Carrier
from backend.schemas import CarrierOut

router = APIRouter(prefix="/api/shipping", tags=["shipping"])


@router.get("/carriers", response_model=list[CarrierOut])
def list_carriers(session: Session = Depends(get_local_session)):
    carriers = session.query(Carrier).all()
    return [CarrierOut(id=c.id, name=c.name) for c in carriers]


@router.get("/calculations")
def list_calculations(session: Session = Depends(get_local_session)):
    results = session.query(CalculationResult).order_by(CalculationResult.created_at.desc()).limit(50).all()
    return [
        {
            "id": r.id,
            "product_sku": r.product_sku,
            "quantity": r.quantity,
            "destination_country": r.destination_country,
            "total_pallets": r.total_pallets,
            "total_weight_kg": r.total_weight_kg,
            "best_carrier": r.best_carrier,
            "best_price": r.best_price,
            "created_at": r.created_at.isoformat(),
        }
        for r in results
    ]
