import io

import pandas as pd
from sqlalchemy.orm import Session

from backend.db.models_local import Carrier, ShippingPrice
from backend.schemas import ImportResult

REQUIRED_COLUMNS = ["destination_country", "weight_from_kg", "weight_to_kg", "price"]

OPTIONAL_COLUMNS = [
    "destination_region",
    "volume_from_m3",
    "volume_to_m3",
    "currency",
    "transit_days",
    "pallet_type",
    "price_per_pallet",
    "service_level",
    "incoterm",
]


def import_prices(
    session: Session,
    file_content: bytes,
    filename: str,
    carrier_name: str | None = None,
) -> ImportResult:
    ext = filename.rsplit(".", 1)[-1].lower()

    if ext == "csv":
        df = pd.read_csv(io.BytesIO(file_content), sep=None, engine="python")
    elif ext in ("xlsx", "xls"):
        df = pd.read_excel(io.BytesIO(file_content))
    else:
        return ImportResult(rows_imported=0, carrier_name="", errors=[f"Format .{ext} nicht unterstützt"])

    df.columns = df.columns.str.strip()

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        return ImportResult(
            rows_imported=0,
            carrier_name="",
            errors=[f"Fehlende Spalten: {', '.join(missing)}"],
        )

    if "carrier" in df.columns and carrier_name is None:
        carrier_name = str(df["carrier"].iloc[0]).strip()

    if not carrier_name:
        carrier_name = filename.rsplit(".", 1)[0]

    carrier = session.query(Carrier).filter(Carrier.name == carrier_name).first()
    if not carrier:
        carrier = Carrier(name=carrier_name)
        session.add(carrier)
        session.flush()

    errors: list[str] = []
    imported = 0

    for idx, row in df.iterrows():
        try:
            price_row = ShippingPrice(
                carrier_id=carrier.id,
                destination_country=str(row["destination_country"]).strip().upper(),
                destination_region=str(row.get("destination_region", "")).strip() or None,
                weight_from_kg=float(row["weight_from_kg"]),
                weight_to_kg=float(row["weight_to_kg"]),
                volume_from_m3=float(row["volume_from_m3"]) if "volume_from_m3" in row and pd.notna(row.get("volume_from_m3")) else None,
                volume_to_m3=float(row["volume_to_m3"]) if "volume_to_m3" in row and pd.notna(row.get("volume_to_m3")) else None,
                price=float(row["price"]),
                currency=str(row.get("currency", "EUR")).strip() if pd.notna(row.get("currency")) else "EUR",
                transit_days=int(row["transit_days"]) if "transit_days" in row and pd.notna(row.get("transit_days")) else None,
                pallet_type=str(row.get("pallet_type", "")).strip() or None,
                price_per_pallet=bool(row.get("price_per_pallet", False)),
                service_level=str(row.get("service_level", "")).strip() or None,
                incoterm=str(row.get("incoterm", "")).strip() or None,
            )
            session.add(price_row)
            imported += 1
        except Exception as e:
            errors.append(f"Zeile {idx + 2}: {e}")

    session.commit()
    return ImportResult(rows_imported=imported, carrier_name=carrier_name, errors=errors)
