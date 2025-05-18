from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional

class UserBase(BaseModel):
    username: str = Field(..., description="Username")
    email: EmailStr = Field(..., description="Email address")
    preferred_languages: List[str] = Field(default_factory=list, description="List of preferred programming languages")

class UserCreate(UserBase):
    """Schema for creating a new user"""
    pass

class User(UserBase):
    """Schema for user with ID and solved problems"""
    id: int = Field(..., description="Unique identifier for the user")
    solved_problems: List[int] = Field(default_factory=list, description="List of solved problem IDs")
