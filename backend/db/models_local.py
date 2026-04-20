from datetime import datetime

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db.connection import Base


class Carrier(Base):
    __tablename__ = "carriers"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255), unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class ShippingPrice(Base):
    __tablename__ = "shipping_prices"

    id: Mapped[int] = mapped_column(primary_key=True)
    carrier_id: Mapped[int] = mapped_column(ForeignKey("carriers.id"))
    carrier: Mapped["Carrier"] = relationship()
    destination_country: Mapped[str] = mapped_column(String(10))
    destination_region: Mapped[str | None] = mapped_column(String(50), nullable=True)
    weight_from_kg: Mapped[float] = mapped_column(Float)
    weight_to_kg: Mapped[float] = mapped_column(Float)
    volume_from_m3: Mapped[float | None] = mapped_column(Float, nullable=True)
    volume_to_m3: Mapped[float | None] = mapped_column(Float, nullable=True)
    price: Mapped[float] = mapped_column(Float)
    currency: Mapped[str] = mapped_column(String(3), default="EUR")
    transit_days: Mapped[int | None] = mapped_column(Integer, nullable=True)
    pallet_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    price_per_pallet: Mapped[bool] = mapped_column(default=False)
    service_level: Mapped[str | None] = mapped_column(String(50), nullable=True)
    incoterm: Mapped[str | None] = mapped_column(String(10), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class CalculationResult(Base):
    __tablename__ = "calculation_results"

    id: Mapped[int] = mapped_column(primary_key=True)
    product_sku: Mapped[str] = mapped_column(String(100))
    quantity: Mapped[int] = mapped_column(Integer)
    destination_country: Mapped[str] = mapped_column(String(10))
    total_pallets: Mapped[int] = mapped_column(Integer)
    total_cartons: Mapped[int] = mapped_column(Integer, default=0)
    total_weight_kg: Mapped[float] = mapped_column(Float)
    total_volume_m3: Mapped[float] = mapped_column(Float)
    chargeable_weight_kg: Mapped[float | None] = mapped_column(Float, nullable=True)
    volumetric_weight_kg: Mapped[float | None] = mapped_column(Float, nullable=True)
    un_number: Mapped[str | None] = mapped_column(String(20), nullable=True)
    hazard_class: Mapped[str | None] = mapped_column(String(10), nullable=True)
    incoterm: Mapped[str | None] = mapped_column(String(10), nullable=True)
    service_level: Mapped[str | None] = mapped_column(String(50), nullable=True)
    best_carrier: Mapped[str | None] = mapped_column(String(255), nullable=True)
    best_price: Mapped[float | None] = mapped_column(Float, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class ShipmentQuoteResult(Base):
    __tablename__ = "shipment_quotes"

    id: Mapped[int] = mapped_column(primary_key=True)
    destination_country: Mapped[str] = mapped_column(String(10))
    package_count: Mapped[int] = mapped_column(Integer)
    total_actual_weight_kg: Mapped[float] = mapped_column(Float)
    volumetric_weight_kg: Mapped[float] = mapped_column(Float)
    chargeable_weight_kg: Mapped[float] = mapped_column(Float)
    total_volume_m3: Mapped[float] = mapped_column(Float)
    un_number: Mapped[str | None] = mapped_column(String(20), nullable=True)
    hazard_class: Mapped[str | None] = mapped_column(String(10), nullable=True)
    incoterm: Mapped[str] = mapped_column(String(10), default="DAP")
    service_level: Mapped[str | None] = mapped_column(String(50), nullable=True)
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)
    best_carrier: Mapped[str | None] = mapped_column(String(255), nullable=True)
    best_price: Mapped[float | None] = mapped_column(Float, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class PalletType(Base):
    __tablename__ = "pallet_types"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    length_cm: Mapped[float] = mapped_column(Float)
    width_cm: Mapped[float] = mapped_column(Float)
    max_height_cm: Mapped[float] = mapped_column(Float)
    max_weight_kg: Mapped[float] = mapped_column(Float)


class CartonType(Base):
    __tablename__ = "carton_types"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    length_cm: Mapped[float] = mapped_column(Float)
    width_cm: Mapped[float] = mapped_column(Float)
    height_cm: Mapped[float] = mapped_column(Float)
    max_weight_kg: Mapped[float] = mapped_column(Float)
