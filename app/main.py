from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from app.api.routes.detect import router as detect_router
from app.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title="UI Elements Detection API",
    description="API for detecting UI elements in screenshots using YOLOv11",
    version="1.0.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(detect_router, prefix="/api/v1", tags=["detection"])

# Mount static files for output images
os.makedirs(settings.OUTPUT_DIR, exist_ok=True)
app.mount("/outputs", StaticFiles(directory=settings.OUTPUT_DIR), name="outputs")


@app.get("/")
async def root():
    return {
        "message": "UI Elements Detection API",
        "version": "1.0.0",
        "endpoints": {
            "detect": "/api/v1/detect",
            "docs": "/docs",
        },
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}
