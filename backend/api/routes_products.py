from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.db.connection import get_inventory_session
from backend.schemas import ProductDimensions
from backend.services.inventory import get_all_products, get_product_by_sku

router = APIRouter(prefix="/api/products", tags=["products"])


@router.get("", response_model=list[ProductDimensions])
def list_products(session: Session = Depends(get_inventory_session)):
    return get_all_products(session)


@router.get("/{sku}", response_model=ProductDimensions)
def get_product(sku: str, session: Session = Depends(get_inventory_session)):
    product = get_product_by_sku(session, sku)
    if not product:
        raise HTTPException(status_code=404, detail=f"Produkt '{sku}' nicht gefunden")
    return product
