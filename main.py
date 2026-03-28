# main.py
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from database import create_table
from routes.contact import router as contact_router

load_dotenv()

app = FastAPI(
    title="Moorthy Portfolio API",
    version="1.0.0"
)

# ── CORS — allow your frontend to call this API ───────────────────────
origins = [
    "http://localhost:3000",                        # local dev
    os.getenv("FRONTEND_URL", ""),                  # production Vercel URL
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Create DB table on startup ────────────────────────────────────────
@app.on_event("startup")
async def startup_event():
    create_table()

# ── Routes ────────────────────────────────────────────────────────────
app.include_router(contact_router, prefix="/api")

# ── Health check ─────────────────────────────────────────────────────
@app.get("/")
def root():
    return {"status": "ok", "message": "Moorthy Portfolio API is running"}


@app.get("/health")
def health_check():
    try:
        conn = get_connection()
        conn.close()
        return {"status": "ok", "database": "connected"}
    except Exception as e:
        return {"status": "error", "database": str(e)}