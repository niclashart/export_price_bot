from pydantic import BaseModel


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


class ShippingOption(BaseModel):
    carrier: str
    price: float
    currency: str = "EUR"
    transit_days: int | None = None


class CalculateRequest(BaseModel):
    product_id: str
    quantity: int
    destination_country: str
    packaging_preference: str = "auto"


class CalculateResponse(BaseModel):
    product: ProductDimensions
    packaging: PackagingResult
    shipping_options: list[ShippingOption]


class ImportResult(BaseModel):
    rows_imported: int
    carrier_name: str
    errors: list[str] = []


class CarrierOut(BaseModel):
    id: int
    name: str
