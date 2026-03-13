"""
main.py - FastAPI application entry point
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import session, questions

app = FastAPI(
    title="Adaptive Diagnostic Engine",
    description="AI-powered adaptive GRE testing using IRT algorithm",
    version="1.0.0",
)

# ── CORS ───────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ────────────────────────────────────────────────────────────────────
app.include_router(session.router)
app.include_router(questions.router)


# ── Health Check ───────────────────────────────────────────────────────────────
@app.get("/", tags=["Health"])
async def root():
    return {
        "status": "running",
        "message": "Adaptive Diagnostic Engine is live 🚀",
        "docs": "/docs",
    }
