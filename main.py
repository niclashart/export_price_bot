from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.config import settings
from backend.db.connection import Base, local_engine
from backend.db.migrate import run_migrations
from backend.api.routes_calc import router as calc_router
from backend.api.routes_import import router as import_router
from backend.api.routes_products import router as products_router
from backend.api.routes_shipping import router as shipping_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    run_migrations(local_engine)
    Base.metadata.create_all(bind=local_engine)
    yield


app = FastAPI(title="Export Price Bot", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(calc_router)
app.include_router(products_router)
app.include_router(import_router)
app.include_router(shipping_router)


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
