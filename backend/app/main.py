from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes_ai import router as ai_router
from app.api.routes_datasets import router as datasets_router
from app.api.routes_sample_datasets import router as sample_datasets_router

app = FastAPI(title="AI Data Insight Agent - EDA API", version="0.2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(datasets_router)
app.include_router(sample_datasets_router)
app.include_router(ai_router)


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}
