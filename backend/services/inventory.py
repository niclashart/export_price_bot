from sqlalchemy.orm import Session

from backend.db.models import Product
from backend.schemas import ProductDimensions


def get_all_products(session: Session) -> list[ProductDimensions]:
    products = session.query(Product).all()
    return [_to_schema(p) for p in products]


def get_product_by_sku(session: Session, sku: str) -> ProductDimensions | None:
    product = session.query(Product).filter(Product.sku == sku).first()
    if not product:
        return None
    return _to_schema(product)


def get_product_dims(product: ProductDimensions) -> tuple[float, float, float, float]:
    l = product.packed_length_cm or product.length_cm
    w = product.packed_width_cm or product.width_cm
    h = product.packed_height_cm or product.height_cm
    wt = product.packed_weight_kg or product.weight_kg
    return l, w, h, wt


def _to_schema(p: Product) -> ProductDimensions:
    return ProductDimensions(
        sku=p.sku,
        name=p.name,
        length_cm=p.length_cm,
        width_cm=p.width_cm,
        height_cm=p.height_cm,
        weight_kg=p.weight_kg,
        packed_length_cm=p.packed_length_cm,
        packed_width_cm=p.packed_width_cm,
        packed_height_cm=p.packed_height_cm,
        packed_weight_kg=p.packed_weight_kg,
        stock_quantity=p.stock_quantity,
    )
