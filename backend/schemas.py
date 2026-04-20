from pydantic import BaseModel


class PackageDimensions(BaseModel):
    length_cm: float
    width_cm: float
    height_cm: float
    actual_weight_kg: float
    quantity: int = 1


class ProductDimensions(BaseModel):
    sku: str
    name: str
    length_cm: float
    width_cm: float
    height_cm: float
    weight_kg: float
    packed_length_cm: float | None = None
    packed_width_cm: float | None = None
    packed_height_cm: float | None = None
    packed_weight_kg: float | None = None
    stock_quantity: int


class PackagingRequest(BaseModel):
    length_cm: float
    width_cm: float
    height_cm: float
    weight_kg: float
    quantity: int
    use_cartons: bool = False


class PackagingResult(BaseModel):
    pallets: int
    pallet_type: str
    cartons: int = 0
    items_per_pallet: int
    items_per_carton: int = 0
    total_weight_kg: float
    total_volume_m3: float
    pallet_length_cm: float | None = None
    pallet_width_cm: float | None = None
    pallet_height_cm: float | None = None


class SurchargeItem(BaseModel):
    name: str
    amount: float
    currency: str = "EUR"


class ShippingOption(BaseModel):
    carrier: str
    price: float
    currency: str = "EUR"
    transit_days: int | None = None
    surcharges: list[SurchargeItem] = []
    total_price: float | None = None
    service_level: str | None = None
    incoterm: str | None = None


class CalculateRequest(BaseModel):
    product_id: str
    quantity: int
    destination_country: str
    packaging_preference: str = "auto"


class CalculateResponse(BaseModel):
    product: ProductDimensions
    packaging: PackagingResult
    shipping_options: list[ShippingOption]
    chargeable_weight_kg: float | None = None


class ShipmentRequest(BaseModel):
    packages: list[PackageDimensions]
    destination_country: str
    origin_country: str = "DE"
    description: str | None = None
    un_number: str | None = None
    hazard_class: str | None = None
    stackable: bool = True
    incoterm: str = "DAP"
    scope: str = "Door to Door"
    service_level: str | None = None


class ShipmentQuoteResponse(BaseModel):
    total_actual_weight_kg: float
    volumetric_weight_kg: float
    chargeable_weight_kg: float
    total_volume_m3: float
    package_count: int
    packages: list[PackageDimensions]
    origin_country: str
    destination_country: str
    description: str | None = None
    un_number: str | None = None
    hazard_class: str | None = None
    stackable: bool = True
    incoterm: str
    scope: str
    shipping_options: list[ShippingOption]


class ImportResult(BaseModel):
    rows_imported: int
    carrier_name: str
    errors: list[str] = []


class CarrierOut(BaseModel):
    id: int
    name: str
