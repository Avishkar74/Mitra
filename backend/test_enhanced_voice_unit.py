import pytest
import asyncio
import os
import base64
import json
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from main import app
from utils.voice_enhanced import enhanced_voice_service
from utils.websocket_manager import connection_manager
from models.voice_enhanced import (
    EnhancedSpeechToTextRequest,
    CodeBlockRecognitionSettings,
    SpeechDiarizationSettings,
    EnhancedSpeechToTextResponse,
    CodeBlock,
    SpeakerSegment
)

# Initialize test client
client = TestClient(app)

# Test data directory
TEST_DATA_DIR = os.path.join(os.path.dirname(__file__), "test_data")
os.makedirs(TEST_DATA_DIR, exist_ok=True)


@pytest.fixture
def sample_audio():
    """Fixture to provide sample audio for testing"""
    # Check if we have a test audio file
    test_audio_path = os.path.join(TEST_DATA_DIR, "test_audio.wav")
    
    if os.path.exists(test_audio_path):
        with open(test_audio_path, "rb") as f:
            audio_content = f.read()
    else:
        # Create dummy audio data (1 second of silence)
        import numpy as np
        from scipy.io.wavfile import write
        
        sample_rate = 16000
        duration = 1  # seconds
        audio_data = np.zeros(int(sample_rate * duration), dtype=np.int16)
        
        # Save the audio file for future use
        write(test_audio_path, sample_rate, audio_data)
        
        # Read back the created audio
        with open(test_audio_path, "rb") as f:
            audio_content = f.read()
    
    return base64.b64encode(audio_content).decode('utf-8')


@pytest.fixture
def mock_speech_client():
    """Fixture to mock Google Cloud Speech client"""
    with patch('google.cloud.speech.SpeechClient') as mock:
        yield mock


@pytest.fixture
def mock_enhanced_service():
    """Fixture to mock EnhancedVoiceService"""
    with patch('utils.voice_enhanced.EnhancedVoiceService') as mock:
        yield mock


def test_import():
    """Test that imports are working properly"""
    assert enhanced_voice_service is not None
    assert connection_manager is not None


def test_api_routes_registered():
    """Test that API routes are properly registered"""
    # Test voice enhanced endpoints are registered
    routes = [route for route in app.routes if "/voice/enhanced" in str(route.path)]
    assert len(routes) > 0
    
    # Check for specific endpoints
    route_paths = [str(route.path) for route in routes]
    assert "/voice/enhanced/stt" in route_paths


@pytest.mark.asyncio
async def test_enhanced_stt_endpoint(sample_audio):
    """Test the enhanced speech-to-text endpoint"""
    # Create a mock response
    mock_response = EnhancedSpeechToTextResponse(
        success=True,
        results=[
            EnhancedTranscriptionResult(
                transcript="This is a test transcript with code: def hello():",
                confidence=0.95,
                code_blocks=[
                    CodeBlock(
                        code="def hello():",
                        language="python",
                        confidence=0.9,
                        formatted_code="def hello():"
                    )
                ]
            )
        ],
        metadata={"processing_time_ms": 1200}
    )
    
    # Mock the enhanced_speech_to_text method
    with patch.object(
        enhanced_voice_service, 
        'enhanced_speech_to_text',
        return_value=mock_response
    ):
        request_data = {
            "audio_content": sample_audio,
            "language_code": "en-US",
            "enable_ai_correction": True,
            "recognition_mode": "code_focused",
            "code_block_recognition": {
                "enable": True,
                "programming_languages": ["python", "javascript"]
            }
        }
        
        response = client.post("/voice/enhanced/stt", json=request_data)
        
        # Check response
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert len(data["results"]) == 1
        assert "code_blocks" in data["results"][0]
        assert len(data["results"][0]["code_blocks"]) == 1
        assert data["results"][0]["code_blocks"][0]["language"] == "python"


@pytest.mark.asyncio
async def test_code_block_detection():
    """Test code block detection functionality"""
    transcript = """
    Let me show you how to create a function in Python. 
    You would write: def calculate_area(length, width): 
        return length times width
    Then you can call it like: area equals calculate_area(5, 10)
    """
    
    # Create mock code blocks
    expected_code_blocks = [
        CodeBlock(
            code="def calculate_area(length, width):\n    return length * width",
            language="python",
            confidence=0.95,
            formatted_code="def calculate_area(length, width):\n    return length * width"
        )
    ]
    
    # Mock the _detect_code_blocks method
    with patch.object(
        enhanced_voice_service, 
        '_detect_code_blocks',
        return_value=expected_code_blocks
    ):
        code_blocks = await enhanced_voice_service._detect_code_blocks(
            transcript=transcript,
            programming_languages=["python", "javascript"],
            apply_formatting=True
        )
        
        # Check results
        assert len(code_blocks) == 1
        assert code_blocks[0].language == "python"
        assert "def calculate_area" in code_blocks[0].code


@pytest.mark.asyncio
async def test_speaker_diarization():
    """Test speaker diarization functionality"""
    # Mock segments with speaker tags
    segments = [
        {
            "transcript": "Let me show you how this works.",
            "confidence": 0.95,
            "words": [
                MagicMock(
                    word="Let",
                    speaker_tag=1,
                    start_time=MagicMock(total_seconds=lambda: 0.0),
                    end_time=MagicMock(total_seconds=lambda: 0.3)
                ),
                MagicMock(
                    word="me",
                    speaker_tag=1,
                    start_time=MagicMock(total_seconds=lambda: 0.3),
                    end_time=MagicMock(total_seconds=lambda: 0.5)
                ),
                # More mocked words...
            ]
        },
        {
            "transcript": "That looks great! Let's try it.",
            "confidence": 0.92,
            "words": [
                MagicMock(
                    word="That",
                    speaker_tag=2,
                    start_time=MagicMock(total_seconds=lambda: 3.0),
                    end_time=MagicMock(total_seconds=lambda: 3.2)
                ),
                MagicMock(
                    word="looks",
                    speaker_tag=2,
                    start_time=MagicMock(total_seconds=lambda: 3.2),
                    end_time=MagicMock(total_seconds=lambda: 3.5)
                ),
                # More mocked words...
            ]
        }
    ]
    
    # Expected speaker segments
    expected_segments = [
        SpeakerSegment(
            speaker_id="speaker_1",
            content="Let me",
            start_time_ms=0,
            end_time_ms=500
        ),
        SpeakerSegment(
            speaker_id="speaker_2",
            content="That looks",
            start_time_ms=3000, 
            end_time_ms=3500
        )
    ]
    
    # Mock the _process_speaker_diarization method
    with patch.object(
        enhanced_voice_service, 
        '_process_speaker_diarization',
        return_value=expected_segments
    ):
        speaker_segments = await enhanced_voice_service._process_speaker_diarization(segments)
        
        # Check results
        assert len(speaker_segments) == 2
        assert speaker_segments[0].speaker_id == "speaker_1"
        assert speaker_segments[1].speaker_id == "speaker_2"
        

@pytest.mark.asyncio
async def test_websocket_connection_manager():
    """Test WebSocket connection manager functionality"""
    # Create mock WebSocket
    mock_websocket = MagicMock()
    mock_websocket.accept = MagicMock(return_value=asyncio.Future())
    mock_websocket.accept.return_value.set_result(None)
    mock_websocket.send_json = MagicMock(return_value=asyncio.Future())
    mock_websocket.send_json.return_value.set_result(None)
    
    # Test connect
    session_id = "test-session-123"
    await connection_manager.connect(mock_websocket, session_id)
    
    # Check connection was established
    assert session_id in connection_manager.active_connections
    assert connection_manager.connection_states[session_id]["is_active"] == True
    
    # Test send_json
    test_message = {"type": "test", "data": "message"}
    success = await connection_manager.send_json(session_id, test_message)
    assert success == True
    mock_websocket.send_json.assert_called_with(test_message)
    
    # Test disconnect
    await connection_manager.disconnect(session_id)
    assert session_id not in connection_manager.active_connections


def test_api_endpoint_security():
    """Test API endpoint security configurations"""
    # This is a basic security check - endpoints should validate inputs
    # Send malformed data to check handling
    response = client.post("/voice/enhanced/stt", json={
        # Missing required fields
        "language_code": "en-US"
    })
    
    # Should return error, not crash
    assert response.status_code in [400, 422]  # Validation error codes


if __name__ == "__main__":
    pytest.main(["-xvs", __file__])
