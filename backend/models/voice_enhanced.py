from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional, Union, Literal

class SpeechDiarizationSettings(BaseModel):
    """Settings for speaker diarization in multi-speaker recordings"""
    enable: bool = Field(True, description="Enable speaker diarization")
    min_speaker_count: int = Field(1, description="Minimum number of speakers to identify")
    max_speaker_count: int = Field(5, description="Maximum number of speakers to identify")

class CodeBlockRecognitionSettings(BaseModel):
    """Settings for code block recognition in speech"""
    enable: bool = Field(True, description="Enable code block recognition")
    programming_languages: List[str] = Field(
        ["python", "javascript", "typescript", "java", "c++", "go"], 
        description="Programming languages to prioritize in recognition"
    )
    format_code: bool = Field(True, description="Apply code formatting to recognized code blocks")

class EnhancedSpeechToTextRequest(BaseModel):
    """Enhanced request model for speech-to-text conversion with programming context"""
    audio_content: str = Field(..., description="Base64-encoded audio content")
    language_code: str = Field("en-US", description="Language code (e.g., 'en-US', 'es-ES')")
    enable_ai_correction: bool = Field(False, description="Whether to apply AI correction for technical terms")
    auto_learn_corrections: bool = Field(False, description="Whether to automatically learn from AI corrections")
    user_id: Optional[str] = Field(None, description="Optional user ID for personalized speech recognition")
    
    # Enhanced features
    enable_real_time_feedback: bool = Field(False, description="Enable real-time feedback during transcription")
    code_block_recognition: Optional[CodeBlockRecognitionSettings] = Field(
        None, description="Settings for code block recognition"
    )
    diarization: Optional[SpeechDiarizationSettings] = Field(
        None, description="Settings for speaker diarization"
    )
    context_phrases: Optional[List[str]] = Field(
        None, description="Additional context phrases to boost recognition"
    )
    session_id: Optional[str] = Field(None, description="Session ID for continuous learning")
    recognition_mode: Literal["general", "code_focused", "pair_programming"] = Field(
        "general", description="Recognition mode to optimize for different scenarios"
    )

class CodeBlock(BaseModel):
    """Model for recognized code blocks in transcriptions"""
    code: str = Field(..., description="The recognized code")
    language: Optional[str] = Field(None, description="The identified programming language")
    confidence: float = Field(..., description="Confidence score for this code block")
    formatted_code: Optional[str] = Field(None, description="Formatted version of the code")
    start_time_ms: Optional[int] = Field(None, description="Start time in milliseconds")
    end_time_ms: Optional[int] = Field(None, description="End time in milliseconds")

class SpeakerSegment(BaseModel):
    """Model for speaker segments in diarized transcriptions"""
    speaker_id: str = Field(..., description="Identifier for the speaker")
    content: str = Field(..., description="The transcribed content for this speaker")
    start_time_ms: Optional[int] = Field(None, description="Start time in milliseconds")
    end_time_ms: Optional[int] = Field(None, description="End time in milliseconds")
    
class EnhancedTranscriptionResult(BaseModel):
    """Enhanced result model for transcription with programming context"""
    transcript: str = Field(..., description="The full transcript text")
    confidence: float = Field(..., description="Overall confidence score")
    code_blocks: Optional[List[CodeBlock]] = Field(None, description="Recognized code blocks")
    speaker_segments: Optional[List[SpeakerSegment]] = Field(None, description="Speaker segments if diarization enabled")
    ai_corrected: bool = Field(False, description="Whether AI correction was applied")
    original_transcript: Optional[str] = Field(None, description="Original transcript before AI correction")
    technical_terms_identified: Optional[List[Dict[str, Any]]] = Field(None, description="Technical terms identified")
    processing_time_ms: Optional[int] = Field(None, description="Processing time in milliseconds")
    
class EnhancedSpeechToTextResponse(BaseModel):
    """Enhanced response model for speech-to-text conversion"""
    success: bool
    results: Optional[List[EnhancedTranscriptionResult]] = None
    error: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    
class FeedbackEvent(BaseModel):
    """Model for real-time feedback events during transcription"""
    event_type: Literal["transcription_progress", "processing_status", "confidence_update", "error"]
    data: Dict[str, Any]
    timestamp: int = Field(..., description="Event timestamp in milliseconds")

class RealTimeFeedbackResponse(BaseModel):
    """Response model for real-time feedback during transcription"""
    success: bool
    events: List[FeedbackEvent]
    error: Optional[str] = None
