from fastapi import APIRouter, HTTPException, Depends, Body
from typing import List, Dict, Any, Optional
import logging
import base64
from models.voice import (
    SpeechToTextRequest,
    SpeechToTextResponse,
    TextToSpeechRequest,
    TextToSpeechResponse,
    VoiceRequest,
    VoiceResponse,
    ListVoicesRequest,
    ListVoicesResponse,
    SpeechCorrectionFeedbackRequest,
    SpeechCorrectionFeedbackResponse
)
from models.response import DataResponse
from utils.voice import voice_service
from utils.gemini import GeminiService
import io
import json

# Configure logger
logger = logging.getLogger(__name__)

# Create router
router = APIRouter()

# Initialize services
gemini_service = GeminiService()

@router.post("/stt", response_model=SpeechToTextResponse)
async def speech_to_text(request: SpeechToTextRequest):
    """
    Convert speech audio to text using Google Cloud Speech-to-Text API
    With optional AI post-processing for technical terms recognition
    """
    try:
        # Decode the base64 audio content
        audio_bytes = base64.b64decode(request.audio_content)
          # Convert speech to text
        result = await voice_service.speech_to_text(
            audio_content=audio_bytes,
            language_code=request.language_code,
            user_id=request.user_id if hasattr(request, 'user_id') else None
        )
        
        # Check if AI correction is requested and we have results
        if request.enable_ai_correction and result.get("success") and result.get("results"):
            try:
                # Get the best transcript
                best_transcript = result["results"][0]["transcript"]
                confidence = result["results"][0]["confidence"]
                
                # Process with AI for technical term correction
                logger.info("Applying AI correction to speech recognition results")
                corrected = await gemini_service.correct_stt_output(best_transcript, confidence)
                
                # If correction was successful, add it as a new result at the beginning
                if corrected.get("was_corrected"):
                    # Move the original first result down, if it was a combined result
                    # Keep its metadata intact
                    first_result = result["results"][0].copy()
                    
                    # Create AI-corrected result as the new top result
                    ai_result = {
                        "transcript": corrected["transcript"],
                        "confidence": corrected["confidence"],
                        "ai_corrected": True,
                        "original_transcript": first_result["transcript"]
                    }
                      # Add the AI result to the beginning
                    result["results"] = [ai_result] + result["results"]
                    result["ai_correction_applied"] = True
                    logger.info(f"AI correction successful: '{best_transcript[:30]}...' → '{corrected['transcript'][:30]}...'")
                    
                    # Optionally learn from the correction for future improvements
                    if request.auto_learn_corrections and hasattr(request, 'user_id'):
                        learn_result = await voice_service.learn_from_correction(
                            original_text=first_result["transcript"],
                            corrected_text=corrected["transcript"],
                            user_id=request.user_id
                        )
                        if learn_result.get("success") and learn_result.get("learned"):
                            result["learning_applied"] = True
                            result["learned_terms"] = learn_result.get("terms", [])
                            logger.info(f"Learned {len(learn_result.get('terms', []))} new technical terms")
            except Exception as correction_error:
                # Log but don't fail if AI correction has an issue
                logger.error(f"AI correction failed: {correction_error}", exc_info=True)
                result["ai_correction_error"] = str(correction_error)
        
        return result
        
    except Exception as e:
        logger.error(f"Error in speech to text conversion: {str(e)}", exc_info=True)
        return SpeechToTextResponse(
            success=False,
            error=f"Error processing speech: {str(e)}"
        )


@router.post("/tts", response_model=TextToSpeechResponse)
async def text_to_speech(request: TextToSpeechRequest):
    """
    Convert text to speech using Google Cloud Text-to-Speech API
    """
    try:
        # Convert text to speech
        result = await voice_service.text_to_speech(
            text=request.text,
            language_code=request.language_code,
            voice_name=request.voice_name,
            speaking_rate=request.speaking_rate
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Error in text to speech conversion: {str(e)}", exc_info=True)
        return TextToSpeechResponse(
            success=False,
            error=f"Error generating speech: {str(e)}"
        )


@router.post("/interaction", response_model=VoiceResponse)
async def voice_interaction(request: VoiceRequest):
    """
    Handle voice interaction with the AI assistant
    1. Convert speech to text
    2. Process the text with the AI
    3. Convert the AI response to speech
    """
    try:
        # Step 1: Convert speech to text
        audio_bytes = base64.b64decode(request.audio_content)
        stt_result = await voice_service.speech_to_text(
            audio_content=audio_bytes,
            language_code=request.language_code
        )
        
        if not stt_result["success"]:
            return VoiceResponse(
                success=False,
                error=f"Speech recognition failed: {stt_result.get('error', 'Unknown error')}"
            )
        
        if not stt_result.get("results") or len(stt_result["results"]) == 0:
            return VoiceResponse(
                success=False,
                error="No speech detected"
            )
        
        # Get the transcribed text
        user_message = stt_result["results"][0]["transcript"]
        
        # Step 2: Process with AI
        ai_response = await gemini_service.answer_question(
            question=user_message,
            question_id=request.question_id
        )
        
        # Step 3: Convert AI response to speech
        tts_result = await voice_service.text_to_speech(
            text=ai_response,
            language_code=request.language_code
        )
        
        # Return combined response
        return VoiceResponse(
            success=True,
            text_response=ai_response,
            audio_content=tts_result.get("audio_content"),
            audio_format=tts_result.get("audio_format")
        )
        
    except Exception as e:
        logger.error(f"Error in voice interaction: {str(e)}", exc_info=True)
        return VoiceResponse(
            success=False,
            error=f"Error processing voice interaction: {str(e)}"
        )


@router.post("/voices", response_model=ListVoicesResponse)
async def list_voices(request: ListVoicesRequest = Body(default={})):
    """
    Get available voices from Google Cloud Text-to-Speech API
    """
    try:
        result = await voice_service.get_available_voices(request.language_code)
        return result
        
    except Exception as e:
        logger.error(f"Error listing voices: {str(e)}", exc_info=True)
        return ListVoicesResponse(
            success=False,
            error=f"Error listing voices: {str(e)}"
        )


@router.post("/stt/feedback", response_model=SpeechCorrectionFeedbackResponse)
async def provide_speech_feedback(request: SpeechCorrectionFeedbackRequest):
    """
    Provide feedback to improve speech recognition by submitting corrections
    """
    try:
        # Learn from the correction
        result = await voice_service.learn_from_correction(
            original_text=request.original_transcript,
            corrected_text=request.corrected_transcript,
            user_id=request.user_id
        )
        
        if result["success"]:
            return SpeechCorrectionFeedbackResponse(
                success=True,
                terms_learned=result.get("terms", [])
            )
        else:
            return SpeechCorrectionFeedbackResponse(
                success=False,
                error=result.get("error", "Unknown error during learning")
            )
    except Exception as e:
        logger.error(f"Error processing speech feedback: {str(e)}", exc_info=True)
        return SpeechCorrectionFeedbackResponse(
            success=False,
            error=f"Error processing feedback: {str(e)}"
        )
