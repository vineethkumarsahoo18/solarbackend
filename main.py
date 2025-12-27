from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from .routers import nasa, annotations, tiles, ai
from .database import init_db

BASE_DIR = Path(__file__).resolve().parent.parent  # project root
TILES_DIR = BASE_DIR / "tiles"
TILES_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Embiggen Your Eyes API", version="1.0.0")

# CORS: allow local dev ports of Vite
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "*",  # relax for hackathon; tighten in production
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static serving for generated tiles
app.mount("/tiles", StaticFiles(directory=TILES_DIR, html=False), name="tiles")

# Include routers
app.include_router(nasa.router, prefix="/api/nasa", tags=["nasa"]) 
app.include_router(annotations.router, prefix="/api/annotations", tags=["annotations"]) 
app.include_router(tiles.router, prefix="/api/tiles", tags=["tiles"]) 
app.include_router(ai.router, prefix="/api/ai", tags=["ai"]) 


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/api/health")
def health():
    return {"status": "ok"}
