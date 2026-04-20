from sqlalchemy.orm import Session

from backend.db.models_local import CalculationResult, ShipmentQuoteResult, ShippingPrice
from backend.schemas import (
    CalculateRequest,
    CalculateResponse,
    PackageDimensions,
    PackagingResult,
    ShipmentQuoteResponse,
    ShipmentRequest,
    ShippingOption,
)
from backend.services.inventory import get_product_by_sku, get_product_dims
from backend.services.packaging import calculate_packaging

VOLUMETRIC_DIVISOR = 6000


def calculate_chargeable_weight(
    packages: list[PackageDimensions],
) -> tuple[float, float, float]:
    total_actual = 0.0
    total_volumetric = 0.0
    for pkg in packages:
        total_actual += pkg.actual_weight_kg * pkg.quantity
        vol_cm3 = pkg.length_cm * pkg.width_cm * pkg.height_cm * pkg.quantity
        total_volumetric += vol_cm3 / VOLUMETRIC_DIVISOR
    chargeable = max(total_actual, total_volumetric)
    return round(total_actual, 2), round(total_volumetric, 2), round(chargeable, 2)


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

    chargeable_wt = _compute_chargeable_from_packaging(packaging)

    options = _find_shipping_options(
        local_session,
        request.destination_country,
        chargeable_wt,
        packaging.total_volume_m3,
    )

    _save_result(local_session, request, packaging, options, chargeable_wt)

    return CalculateResponse(
        product=product,
        packaging=packaging,
        shipping_options=options,
        chargeable_weight_kg=chargeable_wt,
    )


def calculate_shipment(
    request: ShipmentRequest,
    local_session: Session,
) -> ShipmentQuoteResponse:
    actual_wt, vol_wt, chargeable_wt = calculate_chargeable_weight(request.packages)

    total_volume_m3 = sum(
        (p.length_cm * p.width_cm * p.height_cm * p.quantity) / 1_000_000
        for p in request.packages
    )
    package_count = sum(p.quantity for p in request.packages)

    options = _find_shipping_options(
        local_session,
        request.destination_country,
        chargeable_wt,
        round(total_volume_m3, 4),
        service_level=request.service_level,
        incoterm=request.incoterm,
    )

    _save_shipment_result(
        local_session, request, actual_wt, vol_wt, chargeable_wt, total_volume_m3, options
    )

    return ShipmentQuoteResponse(
        total_actual_weight_kg=actual_wt,
        volumetric_weight_kg=vol_wt,
        chargeable_weight_kg=chargeable_wt,
        total_volume_m3=round(total_volume_m3, 4),
        package_count=package_count,
        packages=request.packages,
        origin_country=request.origin_country,
        destination_country=request.destination_country,
        description=request.description,
        un_number=request.un_number,
        hazard_class=request.hazard_class,
        stackable=request.stackable,
        incoterm=request.incoterm,
        scope=request.scope,
        shipping_options=options,
    )


def _compute_chargeable_from_packaging(packaging: PackagingResult) -> float:
    if packaging.pallet_length_cm and packaging.pallet_width_cm and packaging.pallet_height_cm:
        vol_cm3 = (
            packaging.pallets
            * packaging.pallet_length_cm
            * packaging.pallet_width_cm
            * packaging.pallet_height_cm
        )
        volumetric = vol_cm3 / VOLUMETRIC_DIVISOR
        return round(max(packaging.total_weight_kg, volumetric), 2)
    return packaging.total_weight_kg


def _find_shipping_options(
    session: Session,
    country: str,
    chargeable_weight_kg: float,
    volume_m3: float,
    service_level: str | None = None,
    incoterm: str | None = None,
) -> list[ShippingOption]:
    query = session.query(ShippingPrice).filter(
        ShippingPrice.destination_country == country,
        ShippingPrice.weight_from_kg <= chargeable_weight_kg,
        ShippingPrice.weight_to_kg >= chargeable_weight_kg,
    )
    if service_level:
        query = query.filter(
            ShippingPrice.service_level == service_level
        )
    if incoterm:
        query = query.filter(
            ShippingPrice.incoterm == incoterm
        )

    prices = query.all()

    matched = []
    fallback = []
    for p in prices:
        carrier = p.carrier
        opt = ShippingOption(
            carrier=carrier.name,
            price=p.price,
            currency=p.currency,
            transit_days=p.transit_days,
            service_level=p.service_level,
            incoterm=p.incoterm,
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
    chargeable_weight_kg: float | None = None,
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
        chargeable_weight_kg=chargeable_weight_kg,
        best_carrier=best.carrier if best else None,
        best_price=best.price if best else None,
    )
    session.add(result)
    session.commit()


def _save_shipment_result(
    session: Session,
    request: ShipmentRequest,
    actual_wt: float,
    vol_wt: float,
    chargeable_wt: float,
    total_volume_m3: float,
    options: list[ShippingOption],
) -> None:
    best = options[0] if options else None
    result = ShipmentQuoteResult(
        destination_country=request.destination_country,
        package_count=sum(p.quantity for p in request.packages),
        total_actual_weight_kg=actual_wt,
        volumetric_weight_kg=vol_wt,
        chargeable_weight_kg=chargeable_wt,
        total_volume_m3=round(total_volume_m3, 4),
        un_number=request.un_number,
        hazard_class=request.hazard_class,
        incoterm=request.incoterm,
        service_level=request.service_level,
        description=request.description,
        best_carrier=best.carrier if best else None,
        best_price=best.price if best else None,
    )
    session.add(result)
    session.commit()
