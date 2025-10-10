from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api import (
    auth,
    organizations,
    users,
    vks,
    candidates,
    tests,
    attempts,
    evaluations,
    audit,
    documents,
    audio_sessions,
)

app = FastAPI(
    title=settings.app_name,
    description="Smart VK API for digital selection procedures",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.backend_cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["health"])
async def health_check():
    """Health check endpoint"""
    return {"status": "ok"}


@app.get("/", tags=["root"])
async def root():
    """Root endpoint with API information"""
    return {
        "message": "SmartVK API",
        "version": "0.1.0",
        "docs": "/docs",
        "redoc": "/redoc",
    }


# Include all routers
app.include_router(auth.router, prefix="/api")
app.include_router(organizations.router, prefix="/api")
app.include_router(users.router, prefix="/api")
app.include_router(vks.router, prefix="/api")
app.include_router(candidates.router, prefix="/api")
app.include_router(tests.router, prefix="/api")
app.include_router(attempts.router, prefix="/api")
app.include_router(evaluations.router, prefix="/api")
app.include_router(audit.router, prefix="/api")
app.include_router(documents.router, prefix="/api")
app.include_router(audio_sessions.router, prefix="/api")
