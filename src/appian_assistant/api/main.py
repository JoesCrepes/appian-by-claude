"""
FastAPI Application for Appian Assistant

Provides REST API and WebSocket endpoints for the web interface.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging

from .routes import tasks, objects, architecture
from .dependencies import get_assistant
from ..config import Config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup/shutdown."""
    # Startup
    logger.info("Starting Appian Assistant API")
    config = Config.load()
    config.ensure_paths()
    logger.info("Configuration loaded and paths ensured")

    yield

    # Shutdown
    logger.info("Shutting down Appian Assistant API")


# Create FastAPI application
app = FastAPI(
    title="Appian Assistant API",
    description="AI-Powered Appian Development Assistant",
    version="0.1.0",
    lifespan=lifespan,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Exception handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions with JSON response."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail, "status_code": exc.status_code},
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle unexpected exceptions."""
    logger.error(f"Unexpected error: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "details": str(exc)},
    )


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "appian-assistant-api"}


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Appian Assistant API",
        "version": "0.1.0",
        "docs": "/docs",
        "health": "/health",
    }


# Include routers
app.include_router(tasks.router, prefix="/api/tasks", tags=["tasks"])
app.include_router(objects.router, prefix="/api/objects", tags=["objects"])
app.include_router(architecture.router, prefix="/api/architecture", tags=["architecture"])


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "appian_assistant.api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )
