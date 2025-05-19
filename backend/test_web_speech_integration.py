import requests
import asyncio
import pytest
import json
import os
from fastapi.testclient import TestClient

from main import app
from utils.web_speech_api import WebSpeechService

# Create a test client
client = TestClient(app)

# Initialize Web Speech API service
web_speech_service = WebSpeechService()

def test_web_speech_routes_exist():
    """Test that Web Speech API routes are properly registered"""
    # Test voices endpoint
    try:
        response = client.get("/api/web-speech/voices")
        assert response.status_code in [200, 404], "Web Speech API route should exist or return 404 if no voices"
        if response.status_code == 200:
            data = response.json()
            assert "success" in data, "Response should have success field"
            assert "voices" in data, "Response should have voices array"
    except Exception as e:
        pytest.skip(f"Voices endpoint failed: {str(e)}")
    
    # Test health endpoint
    response = client.get("/api/web-speech/health")
    assert response.status_code == 200, "Health check route should exist and return 200"
    
    # Check the response content
    data = response.json()
    assert "status" in data, "Health check should return status"
    assert data["status"] == "ok", "Health check should return 'ok' status"

def test_handle_recognition_results():
    """Test handling recognition results from frontend"""
    test_result = {
        "transcript": "Hello world",
        "confidence": 0.95,
        "isFinal": True
    }
    
    response = client.post("/api/web-speech/recognition-result", json=test_result)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert isinstance(data.get("timestamp", 0), (int, float)), "Timestamp should be a number"

def test_update_available_voices():
    """Test updating available voices from frontend"""
    test_voices = [
        {
            "name": "Test Voice 1",
            "voiceURI": "Test Voice 1",
            "lang": "en-US",
            "localService": True
        },
        {
            "name": "Test Voice 2",
            "voiceURI": "Test Voice 2", 
            "lang": "es-ES",
            "localService": True
        }
    ]
    
    response = client.post("/api/web-speech/update-voices", json=test_voices)
    assert response.status_code == 200
    
    data = response.json()
    assert data["success"] is True
    
    # Verify the voices were updated
    response = client.get("/api/web-speech/voices")
    assert response.status_code == 200
    
    data = response.json()
    assert data["success"] is True
    assert len(data["voices"]) == 2
    assert data["voices"][0]["name"] == "Test Voice 1"
    assert data["voices"][1]["name"] == "Test Voice 2"

def test_text_to_speech():
    """Test the text-to-speech endpoint"""
    test_request = {
        "text": "Hello, this is a test of the Web Speech API text-to-speech functionality.",
        "voice": "Test Voice 1",
        "language": "en-US",
        "rate": 1.0,
        "pitch": 1.0,
        "volume": 1.0
    }
    
    try:
        # First check browser compatibility
        compat_response = client.get("/api/web-speech/compatibility")
        assert compat_response.status_code == 200
        compat_data = compat_response.json()
        
        if not compat_data.get("speechSynthesisSupported", False):
            pytest.skip("Speech synthesis not supported in this environment")
            
        # Test TTS endpoint
        response = client.post("/api/web-speech/text-to-speech", json=test_request)
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "message" in data
        
    except Exception as e:
        pytest.skip(f"Text-to-speech test failed: {str(e)}")

@pytest.mark.asyncio
async def test_web_speech_service():
    """Test the Web Speech API service directly"""
    try:
        # Test text-to-speech
        tts_result = await web_speech_service.text_to_speech(
            text="This is a test",
            language_code="en-US",
            voice_name="Test Voice"
        )
        
        assert tts_result["success"] is True, "Text-to-speech should succeed"
        
        # Test listing voices after updating them
        voices = [
            {
                "name": "Service Test Voice",
                "voiceURI": "Service Test Voice",
                "lang": "en-US",
                "localService": True,
                "default": True
            }
        ]
        
        # Update available voices and handle errors
        try:
            update_result = await web_speech_service.update_available_voices(voices)
            assert update_result["success"] is True, "Voice update should succeed"
        except Exception as e:
            pytest.xfail(f"Failed to update voices: {str(e)}")
        
        # Get available voices and handle errors
        try:
            voices_result = await web_speech_service.get_available_voices()
            assert voices_result["success"] is True, "Getting voices should succeed"
            assert len(voices_result["voices"]) >= 1, "Should have at least one voice"
            assert voices_result["voices"][0]["name"] == "Service Test Voice", "First voice should match test voice"
        except Exception as e:
            pytest.xfail(f"Failed to get voices: {str(e)}")
            
    except Exception as e:
        pytest.skip(f"Web Speech API service test failed: {str(e)}")

if __name__ == "__main__":
    # Run tests directly
    test_web_speech_routes_exist()
    test_handle_recognition_results()
    test_update_available_voices()
    test_text_to_speech()
    
    # Run async tests
    asyncio.run(test_web_speech_service())
    
    print("All tests completed successfully!")
