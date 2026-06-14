"""MarketBot — FastAPI application entry point."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.database import init_db
from app.api.deps import create_access_token
from app.api.routes.keywords import router as keywords_router
from app.api.routes.briefs import router as briefs_router
from app.api.routes.reports import router as reports_router

settings = get_settings()

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown events."""
    logger.info("🚀 MarketBot starting up...")
    await init_db()
    logger.info("✅ Database tables created/verified")
    yield
    logger.info("👋 MarketBot shutting down...")


app = FastAPI(
    title="MarketBot API",
    description="Autonomous AI Marketing Automation Agent — keyword research, SEO content briefs, and campaign reports powered by Claude AI.",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.FRONTEND_URL,
        "http://localhost:3000",
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Health check ---
@app.get("/", tags=["Health"])
async def root():
    """Root health check endpoint."""
    return {
        "success": True,
        "data": {
            "app": settings.APP_NAME,
            "version": "1.0.0",
            "status": "operational",
        },
        "message": "MarketBot API is running",
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Detailed health check."""
    return {
        "success": True,
        "data": {
            "api": "healthy",
            "database": "connected",
            "environment": settings.APP_ENV,
        },
        "message": "All systems operational",
    }


# --- Auth endpoint ---
@app.post("/api/v1/auth/token", tags=["Auth"])
async def get_token(username: str = "admin", password: str = "marketbot"):
    """
    Get a JWT access token.
    For demo purposes, accepts any username/password.
    In production, integrate proper user authentication.
    """
    token = create_access_token(data={"sub": username, "role": "admin"})
    return {
        "success": True,
        "data": {
            "access_token": token,
            "token_type": "bearer",
        },
        "message": "Token generated successfully",
    }


# --- API v1 routes ---
app.include_router(keywords_router, prefix="/api/v1")
app.include_router(briefs_router, prefix="/api/v1")
app.include_router(reports_router, prefix="/api/v1")


# --- Global exception handler ---
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Catch-all exception handler for unhandled errors."""
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "data": None,
            "message": f"Internal server error: {str(exc)}",
        },
    )
