from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Union

class TestCase(BaseModel):
    input: str
    output: str
    explanation: Optional[str] = None

class Example(BaseModel):
    input: str
    output: str
    explanation: Optional[str] = None

class SolutionTemplates(BaseModel):
    java: str
    python: str
    javascript: str
    cpp: str

class QuestionBase(BaseModel):
    title: str = Field(..., description="Title of the coding question")
    description: str = Field(..., description="Detailed description of the problem")
    difficulty: str = Field(..., description="Difficulty level: easy, medium, or hard")
    category: str = Field(..., description="Category or topic of the question")
    constraints: List[str] = Field(default_factory=list, description="Constraints for the problem")
    examples: List[Example] = Field(default_factory=list, description="Example inputs and outputs")
    testCases: List[TestCase] = Field(default_factory=list, description="Test cases for validation")
    solution_templates: Dict[str, str] = Field(..., description="Templates for the solution in different languages")

class QuestionCreate(QuestionBase):
    """Schema for creating a new question"""
    pass

class Question(QuestionBase):
    """Schema for question with ID"""
    id: int = Field(..., description="Unique identifier for the question")
