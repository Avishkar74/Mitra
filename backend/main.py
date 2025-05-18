from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import questions, ai, users

# Initialize FastAPI app
app = FastAPI(
    title="Mitra API",
    description="API for Mitra Coding Companion",
    version="0.1.0",
)

# Set up CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(questions.router, prefix="/api/questions", tags=["Questions"])
app.include_router(ai.router, prefix="/api/ai", tags=["AI"])
app.include_router(users.router, prefix="/api/users", tags=["Users"])

@app.get("/", tags=["Root"])
async def read_root():
    return {"message": "Welcome to Mitra API"}
