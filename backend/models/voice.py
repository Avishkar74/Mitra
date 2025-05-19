from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional, Union

class SpeechToTextRequest(BaseModel):
    """Request model for speech-to-text conversion"""
    audio_content: str = Field(..., description="Base64-encoded audio content")
    language_code: str = Field("en-US", description="Language code (e.g., 'en-US', 'es-ES')")
    enable_ai_correction: bool = Field(False, description="Whether to apply AI correction for technical terms")
    auto_learn_corrections: bool = Field(False, description="Whether to automatically learn from AI corrections")
    user_id: Optional[str] = Field(None, description="Optional user ID for personalized speech recognition")
    
class SpeechToTextResponse(BaseModel):
    """Response model for speech-to-text conversion"""
    success: bool
    results: Optional[List[Dict[str, Any]]] = None
    error: Optional[str] = None

class TextToSpeechRequest(BaseModel):
    """Request model for text-to-speech conversion"""
    text: str = Field(..., description="Text to convert to speech")
    language_code: str = Field("en-US", description="Language code (e.g., 'en-US', 'es-ES')")
    voice_name: str = Field("en-US-Standard-C", description="Voice name")
    speaking_rate: float = Field(1.0, description="Speaking rate (0.25 to 4.0)")

class TextToSpeechResponse(BaseModel):
    """Response model for text-to-speech conversion"""
    success: bool
    audio_content: Optional[str] = None  # Base64-encoded audio
    audio_format: Optional[str] = None
    error: Optional[str] = None

class VoiceRequest(BaseModel):
    """Request model for voice-based assistant interaction"""
    audio_content: str = Field(..., description="Base64-encoded audio content")
    language_code: str = Field("en-US", description="Language code")
    question_id: Optional[int] = Field(None, description="ID of the current question")
    session_id: Optional[str] = Field(None, description="Session ID")

class VoiceResponse(BaseModel):
    """Response model for voice-based assistant interaction"""
    success: bool
    text_response: Optional[str] = None
    audio_content: Optional[str] = None  # Base64-encoded audio
    audio_format: Optional[str] = None
    error: Optional[str] = None

class ListVoicesRequest(BaseModel):
    """Request model for listing available voices"""
    language_code: Optional[str] = Field(None, description="Optional language code to filter voices")

class ListVoicesResponse(BaseModel):
    """Response model for listing available voices"""
    success: bool
    voices: Optional[List[Dict[str, Any]]] = None
    error: Optional[str] = None

class SpeechCorrectionFeedbackRequest(BaseModel):
    """Request model for providing feedback on speech recognition"""
    original_transcript: str = Field(..., description="The original transcript from speech recognition")
    corrected_transcript: str = Field(..., description="The corrected transcript")
    user_id: Optional[str] = Field(None, description="Optional user ID for personalized learning")
    
class SpeechCorrectionFeedbackResponse(BaseModel):
    """Response model for speech recognition feedback"""
    success: bool
    terms_learned: Optional[List[str]] = None
    error: Optional[str] = None
