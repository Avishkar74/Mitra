from fastapi import APIRouter, HTTPException, Body, Depends
from models.ai import CodeAnalysisRequest, CodeAnalysisResponse, AIQuestionRequest, CodeIssue, TestValidationRequest, TestValidationResponse, TestCaseResult
from models.response import StandardResponse
from models.question import CodingQuestion
from utils.gemini import gemini
import json
from typing import List, Dict, Any
from utils.supabase import supabase_client

router = APIRouter()

async def get_question_by_id(question_id: int) -> Dict[str, Any]:
    """Get a question by its ID from the database"""
    response = supabase_client.table("questions").select("*").eq("id", question_id).execute()
    
    if not response.data:
        raise HTTPException(status_code=404, detail=f"Question with ID {question_id} not found")
    
    return response.data[0]

@router.post("/analyze-code", response_model=StandardResponse[CodeAnalysisResponse])
async def analyze_code(request: CodeAnalysisRequest = Body(...)):
    """
    Analyze code using AI and provide feedback
    """
    try:
        # Get question details
        question = await get_question_by_id(request.question_id)
        
        # Use Gemini service to analyze code
        gemini_response = await gemini.analyze_code(
            code=request.code,
            language=request.language,
            question=question
        )
        
        # Parse Gemini's response
        try:
            ai_feedback = json.loads(gemini_response)
            
            # Convert the response to match our model
            code_issues = None
            if ai_feedback.get("code_issues"):
                code_issues = [
                    CodeIssue(
                        line_number=issue.get("line_number"),
                        issue_type=issue.get("issue_type", "general"),
                        message=issue.get("message"),
                        suggestion=issue.get("suggestion")
                    )
                    for issue in ai_feedback.get("code_issues")
                ]
            
            response = CodeAnalysisResponse(
                feedback_type=ai_feedback.get("feedback_type", "general"),
                message=ai_feedback.get("message"),
                emotion=ai_feedback.get("emotion", "neutral"),
                suggestions=ai_feedback.get("suggestions"),
                code_issues=code_issues
            )
        except json.JSONDecodeError:
            # If Gemini doesn't return valid JSON, create a generic response
            response = CodeAnalysisResponse(
                feedback_type="general",
                message="I analyzed your code but couldn't structure the feedback properly. Your solution appears to be working, but I recommend reviewing it again.",
                emotion="neutral",
                suggestions=["Review your code for edge cases"],
                code_issues=None
            )
        
        return StandardResponse(
            data=response,
            message="Code analyzed successfully",
            success=True
        )
    except Exception as e:
        return StandardResponse(
            data=None,
            message=f"Error analyzing code: {str(e)}",
            success=False
        )

@router.post("/ask", response_model=StandardResponse[dict])
async def ask_ai(request: AIQuestionRequest = Body(...)):
    """
    Ask AI a question about code or a coding problem
    """
    try:
        # Prepare the context if we have a question ID
        question_context = None
        if request.question_id:
            question_context = await get_question_by_id(request.question_id)
        
        # Use Gemini service to get an answer
        answer = await gemini.answer_question(
            question=request.question,
            code_snippet=request.code_snippet,
            language=request.language
        )
        
        response = {
            "answer": answer,
            "code_snippet": request.code_snippet
        }
        
        return StandardResponse(
            data=response,
            message="AI response generated successfully",
            success=True
        )
    except Exception as e:        return StandardResponse(
            data=None,
            message=f"Error generating AI response: {str(e)}",
            success=False
        )

@router.post("/validate-code", response_model=StandardResponse[TestValidationResponse])
async def validate_code(request: TestValidationRequest = Body(...)):
    """
    Validate code against test cases using AI
    """
    try:
        # Get question details with test cases
        question = await get_question_by_id(request.question_id)
        
        # Use Gemini service to validate code against test cases
        validation_result = await gemini.validate_with_test_cases(
            code=request.code,
            language=request.language,
            question=question
        )
        
        # Convert to our response model
        test_results = []
        if validation_result.get("test_results"):
            for result in validation_result["test_results"]:
                test_results.append(
                    TestCaseResult(
                        test_case_id=result.get("test_case_id", "unknown"),
                        passed=result.get("passed", False),
                        input=result.get("input", ""),
                        expected_output=result.get("expected_output", ""),
                        actual_output=result.get("actual_output", ""),
                        message=result.get("message", "")
                    )
                )
        
        response = TestValidationResponse(
            passed=validation_result.get("passed", False),
            message=validation_result.get("message", "Code validation completed"),
            test_results=test_results
        )
        
        return StandardResponse(
            data=response,
            message="Code validated with test cases",
            success=True
        )
    except Exception as e:
        return StandardResponse(
            data=None,
            message=f"Error validating code: {str(e)}",
            success=False
        )
