from pydantic import BaseModel, EmailStr, Field
from typing import List, Dict, Any, Optional
from enum import Enum
from datetime import datetime


class UserProgressStatus(str, Enum):
    """Status of user progress on a question"""
    not_started = "not_started"
    in_progress = "in_progress"
    completed = "completed"
    mastered = "mastered"


class QuestionProgress(BaseModel):
    """User's progress on a specific question"""
    question_id: int
    status: UserProgressStatus = UserProgressStatus.not_started
    attempts: int = 0
    last_attempt: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    notes: Optional[str] = None


class User(BaseModel):
    """User model"""
    id: str
    username: str
    email: EmailStr
    created_at: datetime
    last_login: Optional[datetime] = None
    question_progress: Dict[str, QuestionProgress] = {}
    preferences: Dict[str, Any] = {}


class UserCreate(BaseModel):
    """Model for creating a new user"""
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=8)


class UserLogin(BaseModel):
    """Model for user login"""
    email: EmailStr
    password: str


class UserUpdate(BaseModel):
    """Model for updating user information"""
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    email: Optional[EmailStr] = None
    preferences: Optional[Dict[str, Any]] = None