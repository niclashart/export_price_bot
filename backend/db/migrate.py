import sqlalchemy


def _add_column_if_missing(conn, table: str, column: str, col_type: str):
    inspector = sqlalchemy.inspect(conn)
    columns = [c["name"] for c in inspector.get_columns(table)]
    if column not in columns:
        conn.execute(sqlalchemy.text(
            f"ALTER TABLE {table} ADD COLUMN {column} {col_type}"
        ))
        conn.commit()


def run_migrations(engine):
    with engine.connect() as conn:
        _add_column_if_missing(conn, "shipping_prices", "service_level", "VARCHAR(50)")
        _add_column_if_missing(conn, "shipping_prices", "incoterm", "VARCHAR(10)")

        _add_column_if_missing(conn, "calculation_results", "chargeable_weight_kg", "FLOAT")
        _add_column_if_missing(conn, "calculation_results", "volumetric_weight_kg", "FLOAT")
        _add_column_if_missing(conn, "calculation_results", "un_number", "VARCHAR(20)")
        _add_column_if_missing(conn, "calculation_results", "hazard_class", "VARCHAR(10)")
        _add_column_if_missing(conn, "calculation_results", "incoterm", "VARCHAR(10)")
        _add_column_if_missing(conn, "calculation_results", "service_level", "VARCHAR(50)")
