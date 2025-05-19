from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional, Union
from enum import Enum


class QuestionDifficulty(str, Enum):
    """Enum for question difficulty levels"""
    easy = "easy"
    medium = "medium"
    hard = "hard"


class Example(BaseModel):
    """Example for a coding question"""
    input: str
    output: str
    explanation: Optional[str] = None


class TestCase(BaseModel):
    """Test case for a coding question"""
    input: Dict[str, Any]
    output: Any


class CodingQuestion(BaseModel):
    """Model for a coding question"""
    id: int
    title: str
    description: str
    difficulty: QuestionDifficulty
    category: str
    examples: List[Example]
    constraints: List[str]
    test_cases: List[TestCase]
    

class UserQuestion(BaseModel):
    """Model for a user-submitted question for formatting"""
    question_text: str = Field(..., description="The raw question text submitted by the user")
    preferred_language: Optional[str] = Field(None, description="The user's preferred programming language")