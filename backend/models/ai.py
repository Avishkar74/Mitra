from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class CodeAnalysisRequest(BaseModel):
    """Request for code analysis"""
    code: str = Field(..., description="Code to be analyzed")
    language: str = Field(..., description="Programming language of the code")
    question_id: int = Field(..., description="ID of the question being solved")

class CodeIssue(BaseModel):
    """Details of a code issue"""
    line_number: Optional[int] = None
    issue_type: str
    message: str
    suggestion: Optional[str] = None

class CodeAnalysisResponse(BaseModel):
    """Response from code analysis"""
    feedback_type: str = Field(..., description="Type of feedback: syntax, logic, efficiency, or general")
    message: str = Field(..., description="Main feedback message")
    emotion: str = Field(..., description="Suggested emotion for the AI avatar: neutral, positive, concerned, surprised, confused")
    suggestions: Optional[List[str]] = None
    code_issues: Optional[List[CodeIssue]] = None

class AIQuestionRequest(BaseModel):
    """Request for asking AI a question"""
    question: str = Field(..., description="Question to ask the AI")
    code_snippet: Optional[str] = None
    language: Optional[str] = None
    question_id: Optional[int] = None
