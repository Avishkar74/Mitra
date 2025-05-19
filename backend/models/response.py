from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional, Union
from enum import Enum


class ApiResponse(BaseModel):
    """Base API response model"""
    success: bool
    message: Optional[str] = None


class DataResponse(ApiResponse):
    """API response with data"""
    data: Any


class ErrorDetail(BaseModel):
    """Detailed error information"""
    location: Optional[str] = None
    message: str


class ErrorResponse(ApiResponse):
    """API error response"""
    success: bool = False
    errors: Optional[List[ErrorDetail]] = None


class FeedbackType(str, Enum):
    """Types of AI feedback"""
    positive = "positive"
    suggestion = "suggestion"
    warning = "warning"
    error = "error"


class CodeIssue(BaseModel):
    """Code issue identified by AI"""
    line_number: int
    message: str
    suggestion: Optional[str] = None


class AIFeedback(BaseModel):
    """AI feedback on code"""
    feedback_type: FeedbackType
    message: str
    emotion: str
    suggestions: Optional[List[str]] = None
    code_issues: Optional[List[CodeIssue]] = None


class TestResult(BaseModel):
    """Result of a single test case"""
    test_number: int
    passed: bool
    input: Dict[str, Any]
    expected_output: Any
    actual_output: Optional[Any] = None
    explanation: Optional[str] = None


class TestValidationResult(BaseModel):
    """Results of validating code against test cases"""
    passed: bool
    message: str
    test_results: List[TestResult]