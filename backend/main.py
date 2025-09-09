"""
FastAPI main application for DNA Image Encryption
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

from api.endpoints import router


# Create FastAPI application
app = FastAPI(
    title="DNA Image Encryption API",
    description="API for DNA-based image encryption using 2D-LCIC chaotic maps",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router, prefix="/api/v1")


@app.get("/")
async def root():
    """Root endpoint"""
    return JSONResponse(content={
        "message": "DNA Image Encryption API",
        "version": "1.0.0",
        "docs": "/docs",
        "api_prefix": "/api/v1"
    })


@app.get("/status")
async def status():
    """Status endpoint"""
    return JSONResponse(content={
        "status": "running",
        "api": "DNA Image Encryption",
        "version": "1.0.0"
    })


# Exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "Internal server error",
            "detail": str(exc)
        }
    )


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
