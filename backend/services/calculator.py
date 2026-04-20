from sqlalchemy.orm import Session

from backend.db.models_local import CalculationResult, ShippingPrice
from backend.schemas import CalculateRequest, CalculateResponse, PackagingResult, ShippingOption
from backend.services.inventory import get_product_by_sku, get_product_dims
from backend.services.packaging import calculate_packaging


def calculate(
    request: CalculateRequest,
    inventory_session: Session,
    local_session: Session,
) -> CalculateResponse:
    product = get_product_by_sku(inventory_session, request.product_id)
    if not product:
        raise ValueError(f"Produkt '{request.product_id}' nicht gefunden")

    if product.stock_quantity < request.quantity:
        raise ValueError(
            f"Nicht genügend Bestand: {product.stock_quantity} verfügbar, {request.quantity} angefordert"
        )

    l, w, h, wt = get_product_dims(product)

    use_cartons = request.packaging_preference == "carton"
    if request.packaging_preference == "auto":
        use_cartons = False

    packaging = calculate_packaging(l, w, h, wt, request.quantity, use_cartons)

    options = _find_shipping_options(
        local_session,
        request.destination_country,
        packaging.total_weight_kg,
        packaging.total_volume_m3,
    )

    _save_result(local_session, request, packaging, options)

    return CalculateResponse(
        product=product,
        packaging=packaging,
        shipping_options=options,
    )


def _find_shipping_options(
    session: Session,
    country: str,
    weight_kg: float,
    volume_m3: float,
) -> list[ShippingOption]:
    prices = (
        session.query(ShippingPrice)
        .filter(
            ShippingPrice.destination_country == country,
            ShippingPrice.weight_from_kg <= weight_kg,
            ShippingPrice.weight_to_kg >= weight_kg,
        )
        .all()
    )

    matched = []
    fallback = []
    for p in prices:
        carrier = p.carrier
        opt = ShippingOption(
            carrier=carrier.name,
            price=p.price,
            currency=p.currency,
            transit_days=p.transit_days,
        )
        fallback.append(opt)
        if p.volume_from_m3 is not None and p.volume_to_m3 is not None:
            if not (p.volume_from_m3 <= volume_m3 <= p.volume_to_m3):
                continue
        matched.append(opt)

    options = matched if matched else fallback
    options.sort(key=lambda o: o.price)
    return options


def _save_result(
    session: Session,
    request: CalculateRequest,
    packaging: PackagingResult,
    options: list[ShippingOption],
) -> None:
    best = options[0] if options else None
    result = CalculationResult(
        product_sku=request.product_id,
        quantity=request.quantity,
        destination_country=request.destination_country,
        total_pallets=packaging.pallets,
        total_cartons=packaging.cartons,
        total_weight_kg=packaging.total_weight_kg,
        total_volume_m3=packaging.total_volume_m3,
        best_carrier=best.carrier if best else None,
        best_price=best.price if best else None,
    )
    session.add(result)
    session.commit()
