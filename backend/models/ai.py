from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional, Union
from enum import Enum


class CodeAnalysisRequest(BaseModel):
    """Request model for code analysis"""
    code: str = Field(..., description="The code to analyze")
    language: str = Field(..., description="The programming language of the code")
    question_id: Optional[int] = Field(None, description="ID of the question being solved")


class CodeValidationRequest(BaseModel):
    """Request model for code validation against test cases"""
    code: str = Field(..., description="The code to validate")
    language: str = Field(..., description="The programming language of the code")
    question_id: int = Field(..., description="ID of the question being solved")


class QuestionRequest(BaseModel):
    """Request model for AI to answer a question"""
    question: str = Field(..., description="The question being asked")
    code_snippet: Optional[str] = Field(None, description="Optional code snippet for context")
    language: Optional[str] = Field(None, description="The programming language of the code")
    question_id: Optional[int] = Field(None, description="ID of the question being solved")


class FormattedQuestion(BaseModel):
    """Response model for formatted question"""
    title: str
    description: str
    examples: List[Dict[str, Any]]
    constraints: List[str]
    test_cases: List[Dict[str, Any]]
    difficulty_estimate: str


class FormattingRequest(BaseModel):
    """Request model for formatting a question"""
    question_text: str = Field(..., description="Raw question text to format")
    preferred_language: Optional[str] = Field(None, description="Preferred programming language")