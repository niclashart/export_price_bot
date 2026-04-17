from sqlalchemy import Column, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from backend.db.connection import Base


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    sku: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(255))
    length_cm: Mapped[float] = mapped_column(Float)
    width_cm: Mapped[float] = mapped_column(Float)
    height_cm: Mapped[float] = mapped_column(Float)
    weight_kg: Mapped[float] = mapped_column(Float)
    packed_length_cm: Mapped[float | None] = mapped_column(Float, nullable=True)
    packed_width_cm: Mapped[float | None] = mapped_column(Float, nullable=True)
    packed_height_cm: Mapped[float | None] = mapped_column(Float, nullable=True)
    packed_weight_kg: Mapped[float | None] = mapped_column(Float, nullable=True)
    stock_quantity: Mapped[int] = mapped_column(Integer, default=0)
