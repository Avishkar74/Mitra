from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import os
import logging
from dotenv import load_dotenv
from typing import List, Dict, Any, Optional

# Load environment variables
load_dotenv()

# Import API routes
from api.routes.questions import router as questions_router
from api.routes.ai import router as ai_router
from api.routes.users import router as users_router
from api.routes.voice import router as voice_router
from api.routes.voice_enhanced import router as voice_enhanced_router
from api.routes.web_speech import router as web_speech_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Mitra API",
    description="Backend API for Mitra coding platform",
    version="0.1.0",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict this in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(questions_router, prefix="/questions", tags=["questions"])
app.include_router(ai_router, prefix="/ai", tags=["ai"])
app.include_router(users_router, prefix="/users", tags=["users"])
app.include_router(voice_router, prefix="/voice", tags=["voice"])
app.include_router(voice_enhanced_router, prefix="/voice/enhanced", tags=["voice-enhanced"])
app.include_router(web_speech_router, prefix="/api/web-speech", tags=["web-speech"])

# Root/Health check endpoint
@app.get("/", tags=["health"])
async def health_check():
    """
    Health check endpoint to verify the API is running
    """
    return {
        "status": "ok",
        "message": "Mitra API is running",
        "version": "0.1.0",
    }

# Global error handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An unexpected error occurred. Please try again later."},
    )

if __name__ == "__main__":
    import uvicorn
    
    # Start the server
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)