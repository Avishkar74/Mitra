from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Union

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
    
class TestCaseResult(BaseModel):
    """Result of a single test case validation"""
    test_case_id: str
    passed: bool
    input: Union[str, Dict[str, Any], List[Any]]
    expected_output: Union[str, Dict[str, Any], List[Any], int, float, bool]
    actual_output: Union[str, Dict[str, Any], List[Any], int, float, bool]
    message: str

class TestValidationRequest(BaseModel):
    """Request for code validation against test cases"""
    code: str = Field(..., description="Code to be tested")
    language: str = Field(..., description="Programming language of the code")
    question_id: int = Field(..., description="ID of the question being solved")

class TestValidationResponse(BaseModel):
    """Response from test case validation"""
    passed: bool = Field(..., description="Whether all test cases passed")
    message: str = Field(..., description="Overall validation message")
    test_results: List[TestCaseResult] = Field(default_factory=list, description="Results for each test case")
