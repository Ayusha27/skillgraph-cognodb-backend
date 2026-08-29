from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.db import verify_connection, close_driver
from app.routes import router

app = FastAPI(
    title="SkillGraph API",
    description="Graph-backed career pathing & skill gap explorer using CognoDB",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {
        "status": "healthy",
        "service": "SkillGraph CognoDB Backend API",
        "docs": "/docs",
        "health": "/api/health"
    }

@app.on_event("startup")
def startup_event():
    verify_connection()

@app.on_event("shutdown")
def shutdown_event():
    close_driver()

app.include_router(router)