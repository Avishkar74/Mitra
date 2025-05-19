from fastapi import APIRouter, HTTPException, Depends, Body
from typing import List, Dict, Any, Optional
import logging
from models.ai import (
    CodeAnalysisRequest, 
    CodeValidationRequest, 
    QuestionRequest,
    FormattingRequest,
    FormattedQuestion
)
from models.response import (
    DataResponse,
    AIFeedback,
    TestValidationResult,
    FeedbackType
)
from utils.gemini import GeminiService
import json
import os
from pathlib import Path

# Configure logger
logger = logging.getLogger(__name__)

# Create router
router = APIRouter()

# Initialize Gemini service
gemini_service = GeminiService()


@router.post("/analyze-code", response_model=DataResponse)
async def analyze_code(request: CodeAnalysisRequest):
    """
    Analyze code with AI and return feedback
    """
    try:
        # Call Gemini service to analyze the code
        feedback = await gemini_service.analyze_code(
            code=request.code,
            language=request.language,
            question_id=request.question_id
        )
        
        return DataResponse(
            success=True,
            message="Code analysis completed",
            data=feedback
        )
        
    except Exception as e:
        logger.error(f"Error analyzing code: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error analyzing code: {str(e)}"
        )


@router.post("/validate-code", response_model=DataResponse)
async def validate_code(request: CodeValidationRequest):
    """
    Validate code against test cases using AI
    """
    try:
        # Call Gemini service to validate the code
        validation_result = await gemini_service.validate_code(
            code=request.code,
            language=request.language,
            question_id=request.question_id
        )
        
        return DataResponse(
            success=True,
            message="Code validation completed",
            data=validation_result
        )
        
    except Exception as e:
        logger.error(f"Error validating code: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error validating code: {str(e)}"
        )


@router.post("/ask", response_model=DataResponse)
async def ask_ai(request: QuestionRequest):
    """
    Ask the AI a question about code or programming
    """
    try:
        # Call Gemini service to answer the question
        answer = await gemini_service.answer_question(
            question=request.question,
            code_snippet=request.code_snippet,
            language=request.language,
            question_id=request.question_id
        )
        
        return DataResponse(
            success=True,
            message="Question answered",
            data={"answer": answer}
        )
        
    except Exception as e:
        logger.error(f"Error answering question: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error answering question: {str(e)}"
        )


@router.post("/format-question", response_model=DataResponse)
async def format_question(request: FormattingRequest):
    """
    Format a user-pasted question using AI
    """
    try:
        # Call Gemini service to format the question
        formatted = await gemini_service.format_question(
            question_text=request.question_text,
            preferred_language=request.preferred_language
        )
        
        return DataResponse(
            success=True,
            message="Question formatted successfully",
            data=formatted
        )
        
    except Exception as e:
        logger.error(f"Error formatting question: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error formatting question: {str(e)}"
        )