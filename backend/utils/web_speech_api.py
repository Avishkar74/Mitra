"""
Web Speech API integration for browser-based speech recognition and synthesis.
This module provides a Python interface for the frontend to communicate with,
but the actual speech processing happens in the browser using Web Speech API.
"""
import asyncio
import json
import logging
from typing import Dict, Any, List, Optional

# Configure logger
logger = logging.getLogger(__name__)

class WebSpeechService:
    """Service for browser-based speech recognition and synthesis using Web Speech API"""
    
    def __init__(self):
        """Initialize the Web Speech API service"""
        logger.info("Initializing Web Speech API service")
        self.available_voices = []
        self.recognition_errors = 0
        self.max_recognition_errors = 4  # Allow 3 retries before reset (4th error triggers reset)
        self.last_successful_transcript = None
        self.recognition_active = False
    
    async def get_available_voices(self):
        """
        Return available voices from the Web Speech API.
        This is a placeholder - actual voices will be retrieved from the browser.
        """
        # This will be populated from the frontend
        return {
            "success": True,
            "voices": self.available_voices or [
                {
                    "name": "Web Speech API Voice",
                    "gender": "neutral",
                    "language_codes": ["en-US"]
                }
            ]
        }
    
    async def update_available_voices(self, voices: List[Dict[str, Any]]):
        """Update the list of available voices from the browser"""
        self.available_voices = voices
        logger.info(f"Updated available voices: {len(voices)} voices")
        return {"success": True}
    
    async def speech_to_text(self, language_code: str = "en-US", continuous: bool = False) -> Dict[str, Any]:
        """
        Speech-to-text using Web Speech API.
        This is a placeholder for the API - the actual recognition happens in the browser.
        
        Args:
            language_code: Language code (e.g., 'en-US')
            continuous: Whether to perform continuous recognition
            
        Returns:
            Dictionary with transcription result placeholder
        """
        # This is a placeholder - the actual implementation will be triggered from the frontend
        return {
            "success": True,
            "message": "Web Speech API recognition must be triggered from the browser",
            "results": []
        }
    
    async def text_to_speech(self, text: str, language_code: str = "en-US", voice_name: Optional[str] = None,
                           speaking_rate: float = 1.0, pitch: float = 1.0, volume: float = 1.0) -> Dict[str, Any]:
        """
        Text-to-speech using Web Speech API.
        This is a placeholder for the API - the actual synthesis happens in the browser.
        
        Args:
            text: Text to convert to speech
            language_code: Language code (e.g., 'en-US')
            voice_name: Name of voice to use (if supported)
            speaking_rate: Speaking rate (0.1 to 10)
            pitch: Voice pitch (0 to 2)
            volume: Voice volume (0 to 1)
            
        Returns:
            Dictionary with synthesis result placeholder
        """
        # This is a placeholder - the actual implementation will be triggered from the frontend
        return {
            "success": True,
            "message": "Web Speech API synthesis must be triggered from the browser",
            "text": text,
            "options": {
                "language": language_code,
                "voice": voice_name,
                "rate": speaking_rate,
                "pitch": pitch,
                "volume": volume
            }
        }
    
    async def check_compatibility(self) -> Dict[str, bool]:
        """Check browser compatibility for Web Speech API features"""
        # This will be populated from the frontend
        return {
            "speechSynthesisSupported": True,
            "speechRecognitionSupported": True,
            "continuousRecognitionSupported": True
        }
    
    async def reset_error_count(self) -> None:
        """Reset the recognition error counter after successful retry"""
        self.recognition_errors = 0
        logger.info("Recognition error count reset after successful retry")
    
    async def handle_recognition_error(self, error: str) -> Dict[str, Any]:
        """Handle speech recognition errors with recovery logic"""
        self.recognition_errors += 1
        logger.warning(f"Speech recognition error ({self.recognition_errors}/{self.max_recognition_errors}): {error}")
        
        if error == "No transcript in result":
            # Reset error count for empty transcript since it's not part of the retry sequence
            self.recognition_errors = 0
            return {
                "success": False,
                "error": error,
                "recovery_action": "retry"
            }
            
        # For first and second errors, return retry
        if self.recognition_errors <= 2:
            return {
                "success": False,
                "error": error,
                "recovery_action": "retry"
            }
            
        # For third and fourth errors, return reset
        if self.recognition_errors >= self.max_recognition_errors:
            # On 4th error, reset everything
            self.recognition_errors = 0
            await self.reset_recognition()
        
        return {
            "success": False,
            "error": f"Too many recognition errors ({self.recognition_errors}). Recognition reset.",
            "recovery_action": "reset"
        }
    
    async def reset_recognition(self) -> Dict[str, Any]:
        """Reset speech recognition state after errors"""
        self.recognition_active = False
        self.last_successful_transcript = None
        logger.info("Speech recognition reset")
        return {
            "success": True,
            "message": "Recognition reset successfully"
        }
    
    async def handle_recognition_result(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Process speech recognition result with error handling"""
        try:
            if not result.get("transcript"):
                return await self.handle_recognition_error("No transcript in result")
            
            # Reset error count on successful recognition
            if result.get("isFinal", False):
                await self.reset_error_count()
                self.last_successful_transcript = result["transcript"]
            
            # Detect if this is a command
            is_command = any(cmd in result["transcript"].lower() for cmd in [
                "run", "debug", "stop", "clear", "reset", "change", "switch"
            ])
            
            # Process the result
            processed_result = {
                "success": True,
                "transcript": result["transcript"],
                "confidence": result.get("confidence", 0.0),
                "isFinal": result.get("isFinal", False),
                "is_command": is_command,
                "timestamp": result.get("timestamp", None)
            }
            
            logger.info(f"Processed recognition result: {processed_result['transcript']}")
            return processed_result
            
        except Exception as e:
            logger.error(f"Error processing recognition result: {str(e)}")
            return await self.handle_recognition_error(str(e))

# Create a singleton instance
web_speech_service = WebSpeechService()
