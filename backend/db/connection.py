from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from backend.config import settings


class Base(DeclarativeBase):
    pass


inventory_engine = create_engine(settings.INVENTORY_DB_URL)
InventorySession = sessionmaker(bind=inventory_engine)

local_engine = create_engine(settings.LOCAL_DB_URL)
LocalSession = sessionmaker(bind=local_engine)


def get_inventory_session():
    session = InventorySession()
    try:
        yield session
    finally:
        session.close()


def get_local_session():
    session = LocalSession()
    try:
        yield session
    finally:
        session.close()
