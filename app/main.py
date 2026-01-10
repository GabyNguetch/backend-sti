from fastapi import FastAPI
from app.api.v1 import router as v1_router
from app.database.connection import engine, Base

app = FastAPI(
    title="FastAPI LLM Proxy",
    version="1.0.0"
)

Base.metadata.create_all(bind=engine)

app.include_router(v1_router, prefix="/api/v1")