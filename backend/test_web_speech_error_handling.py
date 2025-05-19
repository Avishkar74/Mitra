"""
Test enhanced error handling in Web Speech API integration
"""
import pytest
import asyncio
from utils.web_speech_api import WebSpeechService

# Initialize service
web_speech_service = WebSpeechService()

@pytest.mark.asyncio
async def test_recognition_error_handling():
    """Test error handling and recovery in speech recognition"""
    print("\n=== Testing Speech Recognition Error Handling ===")
    
    try:
        # Test case 1: Empty transcript
        print("\nTesting empty transcript handling...")
        result = await web_speech_service.handle_recognition_result({
            "transcript": "",
            "confidence": 0.0,
            "isFinal": True
        })
        assert not result["success"], "Should fail on empty transcript"
        assert "error" in result, "Should include error message"
        print("✓ Empty transcript handled correctly")
        
        # Test case 2: Multiple errors trigger reset
        print("\nTesting multiple error recovery...")
        for i in range(4):  # Trigger max_recognition_errors + 1
            error_result = await web_speech_service.handle_recognition_error(f"Test error {i+1}")
            if i < 2:
                assert error_result["recovery_action"] == "retry", f"Error {i+1} should suggest retry"
            else:
                assert error_result["recovery_action"] == "reset", f"Error {i+1} should trigger reset"
        print("✓ Multiple error recovery working correctly")
        
        # Test case 3: Successful recognition resets error count
        print("\nTesting error count reset on success...")
        success_result = await web_speech_service.handle_recognition_result({
            "transcript": "Hello Mitra",
            "confidence": 0.95,
            "isFinal": True
        })
        assert success_result["success"], "Should succeed with valid transcript"
        assert web_speech_service.recognition_errors == 0, "Error count should reset"
        print("✓ Error count reset on successful recognition")
        
        # Test case 4: Command detection
        print("\nTesting command detection...")
        command_tests = [
            ("run the tests", True),
            ("debug this code", True),
            ("hello world", False),
            ("switch to python", True),
            ("how are you", False)
        ]
        
        for transcript, should_be_command in command_tests:
            result = await web_speech_service.handle_recognition_result({
                "transcript": transcript,
                "confidence": 0.9,
                "isFinal": True
            })
            assert result["is_command"] == should_be_command, \
                f"Command detection failed for '{transcript}'"
        print("✓ Command detection working correctly")
        
        # Test case 5: Reset functionality
        print("\nTesting recognition reset...")
        reset_result = await web_speech_service.reset_recognition()
        assert reset_result["success"], "Reset should succeed"
        assert web_speech_service.recognition_errors == 0, "Reset should clear error count"
        assert not web_speech_service.recognition_active, "Reset should deactivate recognition"
        print("✓ Recognition reset working correctly")
        
    except AssertionError as e:
        print(f"❌ Test failed: {str(e)}")
        raise
    except Exception as e:
        print(f"❌ Unexpected error: {str(e)}")
        raise

    print("\n✓ All error handling tests completed successfully!")

if __name__ == "__main__":
    asyncio.run(test_recognition_error_handling())
