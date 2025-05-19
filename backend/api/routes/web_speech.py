"""API routes for Web Speech API integration"""
from fastapi import APIRouter, HTTPException, WebSocket, Depends
from typing import Dict, Any, Optional, List
import logging
import json
import time as import_time
from pydantic import BaseModel
from utils.web_speech_api import web_speech_service
from fastapi.responses import JSONResponse

# Configure logger
logger = logging.getLogger(__name__)

# Create router
router = APIRouter()

# Define models
class WebSpeechVoice(BaseModel):
    """Model for Web Speech API voice"""
    name: str
    lang: str 
    voiceURI: str
    localService: bool = True
    default: bool = False

class WebSpeechVoiceList(BaseModel):
    """List of available voices from Web Speech API"""
    voices: List[WebSpeechVoice]

class WebSpeechRecognitionResult(BaseModel):
    """Recognition result from Web Speech API"""
    transcript: str
    confidence: float
    isFinal: bool = True
    
class WebSpeechSynthesisRequest(BaseModel):
    """Request model for speech synthesis using Web Speech API"""
    text: str
    language: str = "en-US"
    voice: Optional[str] = None
    rate: float = 1.0
    pitch: float = 1.0
    volume: float = 1.0

@router.post("/voices/update")
async def update_available_voices(voices: WebSpeechVoiceList):
    """Update the list of available voices from the browser"""
    try:
        # Convert to the format expected by the service
        voice_list = [
            {
                "name": voice.name,
                "language_codes": [voice.lang],
                "voiceURI": voice.voiceURI,
                "localService": voice.localService,
                "default": voice.default
            }
            for voice in voices.voices
        ]
        
        result = await web_speech_service.update_available_voices(voice_list)
        return result
    except Exception as e:
        logger.error(f"Error updating available voices: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error updating available voices: {str(e)}")
        
@router.post("/update-voices")
async def update_voices_alt(voices: List[Dict[str, Any]]):
    """Alternative endpoint for updating voices (for test compatibility)"""
    try:
        # Convert to the format expected by the service
        voice_list = [
            {
                "name": voice.get("name", "Unknown"),
                "language_codes": [voice.get("lang", "en-US")],
                "voiceURI": voice.get("voiceURI", ""),
                "localService": voice.get("localService", True),
                "default": voice.get("default", False)
            }
            for voice in voices
        ]
        
        result = await web_speech_service.update_available_voices(voice_list)
        return result
    except Exception as e:
        logger.error(f"Error updating available voices: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error updating available voices: {str(e)}")

@router.get("/voices")
async def get_available_voices():
    """Get the list of available voices"""
    try:
        result = await web_speech_service.get_available_voices()
        return result
    except Exception as e:
        logger.error(f"Error getting available voices: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting available voices: {str(e)}")

@router.post("/recognition/result")
async def handle_recognition_result(result: WebSpeechRecognitionResult):
    """Handle speech recognition result from the browser"""
    try:
        processed_result = await web_speech_service.handle_recognition_result(result.dict())
        return processed_result
    except Exception as e:
        logger.error(f"Error handling recognition result: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error handling recognition result: {str(e)}")

@router.post("/recognition-result")
async def handle_recognition_result_alt(result: WebSpeechRecognitionResult):
    """Alternative endpoint for handling speech recognition result (for test compatibility)"""
    try:
        processed_result = await web_speech_service.handle_recognition_result(result.dict())
        # Add timestamp for test compatibility
        processed_result["timestamp"] = import_time.time()
        return processed_result
    except Exception as e:
        logger.error(f"Error handling recognition result: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error handling recognition result: {str(e)}")

@router.post("/synthesis")
async def text_to_speech(request: WebSpeechSynthesisRequest):
    """Text to speech using Web Speech API"""
    try:
        result = await web_speech_service.text_to_speech(
            text=request.text,
            language_code=request.language,
            voice_name=request.voice,
            speaking_rate=request.rate,
            pitch=request.pitch,
            volume=request.volume
        )
        return result
    except Exception as e:
        logger.error(f"Error with text-to-speech: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error with text-to-speech: {str(e)}")
        
@router.post("/text-to-speech")
async def text_to_speech_alt(request: Dict[str, Any]):
    """Alternative endpoint for text-to-speech (for test compatibility)"""
    try:
        result = await web_speech_service.text_to_speech(
            text=request.get("text", ""),
            language_code=request.get("language", "en-US"),
            voice_name=request.get("voice"),
            speaking_rate=request.get("rate", 1.0),
            pitch=request.get("pitch", 1.0),
            volume=request.get("volume", 1.0)
        )
        return result
    except Exception as e:
        logger.error(f"Error with text-to-speech: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error with text-to-speech: {str(e)}")

@router.get("/health")
async def health_check():
    """Health check endpoint for Web Speech API integration"""
    return {
        "status": "ok",
        "message": "Web Speech API integration is operational",
        "features": {
            "speech_recognition": True,
            "text_to_speech": True,
            "websocket_support": True
        }
    }

# WebSocket support for real-time speech recognition
@router.websocket("/ws/recognition")
async def websocket_recognition(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            data_json = json.loads(data)
            
            # Process the received data
            if data_json.get("type") == "recognition_result":
                result = data_json.get("result", {})
                processed_result = await web_speech_service.handle_recognition_result(result)
                await websocket.send_text(json.dumps(processed_result))
            elif data_json.get("type") == "error":
                logger.error(f"Error from client: {data_json.get('message', 'Unknown error')}")
            else:
                logger.warning(f"Unknown message type: {data_json.get('type', 'no type')}")
                
    except Exception as e:
        logger.error(f"WebSocket error: {str(e)}")
    finally:
        await websocket.close()
