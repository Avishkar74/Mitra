from fastapi import APIRouter, HTTPException, Depends, Body, Path, Query
from typing import List, Dict, Any, Optional
import logging
from models.user import (
    User,
    UserCreate,
    UserUpdate, 
    UserProgressStatus,
    QuestionProgress
)
from models.response import DataResponse
from datetime import datetime
import json
import os
from pathlib import Path

# Configure logger
logger = logging.getLogger(__name__)

# Create router
router = APIRouter()

# In-memory storage for users (will be replaced with database later)
users_data_file = Path(__file__).parent.parent.parent / "data" / "users.json"
users: Dict[str, User] = {}

# Sample user for initial development
SAMPLE_USER_ID = "sample-user-001"

# Create the data directory if it doesn't exist
os.makedirs(os.path.dirname(users_data_file), exist_ok=True)

# Load users from file or initialize with sample data
try:
    if os.path.exists(users_data_file):
        with open(users_data_file, "r") as f:
            users_raw = json.load(f)
            users = {user_id: User.model_validate(user_data) for user_id, user_data in users_raw.items()}
    else:
        # Create sample user
        sample_user = User(
            id=SAMPLE_USER_ID,
            username="sampleuser",
            email="user@example.com",
            created_at=datetime.now(),
            last_login=datetime.now(),
            question_progress={},
            preferences={
                "preferred_language": "python",
                "theme": "dark",
                "code_font_size": 14
            }
        )
        
        # Add sample user to users dictionary
        users[SAMPLE_USER_ID] = sample_user
        
        # Save to file
        with open(users_data_file, "w") as f:
            users_dict = {user_id: user.model_dump() for user_id, user in users.items()}
            json.dump(users_dict, f, indent=2, default=str)
            
except Exception as e:
    logger.error(f"Error loading users data: {e}")
    # Initialize with empty dict if there's an error
    users = {}
    
    # Create sample user if we had an error
    sample_user = User(
        id=SAMPLE_USER_ID,
        username="sampleuser",
        email="user@example.com",
        created_at=datetime.now(),
        last_login=datetime.now()
    )
    users[SAMPLE_USER_ID] = sample_user


# Helper function to save users to file
def save_users():
    try:
        with open(users_data_file, "w") as f:
            users_dict = {user_id: user.model_dump() for user_id, user in users.items()}
            json.dump(users_dict, f, indent=2, default=str)
    except Exception as e:
        logger.error(f"Error saving users data: {e}")


@router.get("/progress", response_model=DataResponse)
async def get_user_progress(
    user_id: str = Query(SAMPLE_USER_ID, description="User ID (defaults to sample user)")
):
    """
    Get the user's progress on all questions
    """
    if user_id not in users:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")
    
    user = users[user_id]
    
    return DataResponse(
        success=True,
        message="User progress retrieved",
        data={
            "user_id": user_id,
            "question_progress": user.question_progress
        }
    )


@router.post("/progress", response_model=DataResponse)
async def update_user_progress(
    question_id: int = Body(..., embed=True),
    status: UserProgressStatus = Body(..., embed=True),
    user_id: str = Body(SAMPLE_USER_ID, embed=True)
):
    """
    Update the user's progress on a specific question
    """
    if user_id not in users:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")
    
    user = users[user_id]
    question_id_str = str(question_id)
    
    # Get existing progress or create new
    if question_id_str in user.question_progress:
        progress = user.question_progress[question_id_str]
    else:
        progress = QuestionProgress(question_id=question_id)
        
    # Update progress
    progress.status = status
    progress.attempts += 1
    progress.last_attempt = datetime.now()
    
    if status == UserProgressStatus.completed:
        progress.completed_at = datetime.now()
    
    # Save progress
    user.question_progress[question_id_str] = progress
    
    # Save users to file
    save_users()
    
    return DataResponse(
        success=True,
        message="Progress updated successfully",
        data=progress.model_dump()
    )


@router.get("/session", response_model=DataResponse)
async def get_session_data(
    session_id: str = Query(..., description="Session ID"),
    user_id: str = Query(SAMPLE_USER_ID, description="User ID (defaults to sample user)")
):
    """
    Get session data (current question, code drafts, etc.)
    """
    if user_id not in users:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")
    
    user = users[user_id]
    
    # In a real implementation, we'd retrieve session data from a database
    # For now, just return a mock response
    return DataResponse(
        success=True,
        message="Session data retrieved",
        data={
            "session_id": session_id,
            "user_id": user_id,
            "last_question_id": user.preferences.get("last_question_id"),
            "code_drafts": {}  # In a real implementation, we'd store code drafts per question
        }
    )