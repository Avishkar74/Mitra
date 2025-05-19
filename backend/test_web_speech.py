import asyncio
import os
import base64
import json
import time

from utils.web_speech_api import WebSpeechService

# Initialize Web Speech API service
web_speech_service = WebSpeechService()

async def test_web_speech_service():
    """Test the Web Speech API service functionality"""
    try:
        print("Testing text-to-speech with Web Speech API...")
        
        # Test text-to-speech
        tts_result = await web_speech_service.text_to_speech(
            text="Hello! This is a test of the Web Speech API text-to-speech functionality in Mitra. How does my voice sound?",
            language_code="en-US",
            voice_name="en-US-Standard-F"  # This might be ignored as Web Speech API uses browser voices
        )
        
        if tts_result["success"]:
            print("Text-to-Speech succeeded!")
            # For Web Speech API, we don't need to save audio as it's played by the browser
            print("Audio would be played by the browser")
        else:
            print(f"Text-to-Speech failed: {tts_result.get('error')}")
        
        print("\nListing available voices...")
        # Test listing voices
        voices_result = await web_speech_service.get_available_voices()
        
        if voices_result["success"]:
            print(f"Found {len(voices_result['voices'])} voices")
            print("First 5 available voices:")
            for i, voice in enumerate(voices_result["voices"][:5]):
                print(f"  {i+1}. {voice['name']} ({voice.get('gender', 'unknown')}, {voice.get('language_codes', ['unknown'])})")
        else:
            print(f"Listing voices failed: {voices_result.get('error')}")
            
    except Exception as e:
        print(f"Error testing Web Speech API service: {str(e)}")


async def handle_recognition_result(result):
    """Demo function to handle a speech recognition result"""
    print("\nReceived recognition result:")
    print(f"Transcript: {result.get('transcript', 'No transcript')}")
    print(f"Confidence: {result.get('confidence', 'No confidence')}")
    print(f"Is Final: {result.get('isFinal', False)}")


async def test_speech_recognition():
    """Test speech recognition with Web Speech API"""
    print("\n=== Testing Speech Recognition with Web Speech API ===")
    print("Note: This function simulates receiving speech recognition results from the frontend.")
    print("In a real scenario, recognition happens in the browser and results are sent to the backend.")
    
    # Test cases for different scenarios
    mock_results = [
        # Regular speech
        {"transcript": "Hello", "confidence": 0.85, "isFinal": False},
        {"transcript": "Hello Mitra", "confidence": 0.9, "isFinal": False},
        {"transcript": "Hello Mitra, how are you today?", "confidence": 0.95, "isFinal": True},
        
        # Programming terms
        {"transcript": "create a for loop", "confidence": 0.82, "isFinal": True},
        {"transcript": "declare a variable X equals 5", "confidence": 0.88, "isFinal": True},
        
        # Code commands
        {"transcript": "run test function", "confidence": 0.91, "isFinal": True},
        {"transcript": "debug this code", "confidence": 0.89, "isFinal": True}
    ]
    
    print("\nTesting recognition results processing...")
    for i, result in enumerate(mock_results, 1):
        try:
            # Process the result
            process_result = await web_speech_service.handle_recognition_result(result)
            
            # Verify result processing
            assert process_result["success"] is True, f"Failed to process result {i}"
            assert "transcript" in process_result, f"Missing transcript in result {i}"
            assert "confidence" in process_result, f"Missing confidence in result {i}"
            
            # Check command detection for relevant phrases
            if "run" in result["transcript"] or "debug" in result["transcript"]:
                assert process_result.get("is_command", False), \
                    f"Failed to detect command in '{result['transcript']}'"
            
            # Display result for feedback
            await handle_recognition_result(process_result)
            await asyncio.sleep(0.5)  # Shorter delay for testing
            print(f"✓ Test case {i} passed")
            
        except AssertionError as e:
            print(f"✗ Test case {i} failed: {str(e)}")
            raise
        except Exception as e:
            print(f"✗ Test case {i} failed with error: {str(e)}")
            raise
    
    print("\nSpeech recognition simulation completed successfully")


async def test_voice_selection():
    """Test voice selection with Web Speech API"""
    print("\n=== Testing Voice Selection with Web Speech API ===")
    
    try:
        # Test realistic browser voices
        mock_voices = [
            {
                "name": "Microsoft David - English (United States)",
                "voiceURI": "Microsoft David - English (United States)",
                "lang": "en-US",
                "localService": True,
                "default": True
            },
            {
                "name": "Microsoft Zira - English (United States)",
                "voiceURI": "Microsoft Zira - English (United States)",
                "lang": "en-US",
                "localService": True
            },
            {
                "name": "Microsoft Hazel - English (United Kingdom)",
                "voiceURI": "Microsoft Hazel - English (United Kingdom)", 
                "lang": "en-GB",
                "localService": True
            }
        ]
        
        # Test browser compatibility first
        print("Checking browser compatibility...")
        compat_result = await web_speech_service.check_compatibility()
        if not compat_result.get("speechSynthesisSupported"):
            print("⚠️ Speech synthesis not supported in this environment")
            return
            
        # Update available voices in the service
        print("Updating available voices...")
        update_result = await web_speech_service.update_available_voices(mock_voices)
        
        assert update_result["success"], "Voice update should succeed"
        print("✓ Successfully updated available voices")
        
        # Get available voices and validate
        print("\nGetting available voices...")
        voices_result = await web_speech_service.get_available_voices()
        
        assert voices_result["success"], "Getting voices should succeed"
        print(f"✓ Found {len(voices_result['voices'])} voices")
        
        # Verify voice properties
        for voice in voices_result["voices"]:
            assert "name" in voice, "Voice should have name"
            assert "lang" in voice, "Voice should have language code"
            assert "voiceURI" in voice, "Voice should have URI"
            print(f"  • {voice['name']} ({voice.get('lang', 'unknown')})")
            
        # Test voice selection
        print("\nTesting voice selection...")
        default_voice = next((v for v in voices_result["voices"] if v.get("default")), None)
        assert default_voice, "Should have a default voice"
        print(f"✓ Default voice: {default_voice['name']}")
        
        # Test language filtering
        en_voices = [v for v in voices_result["voices"] if v["lang"].startswith("en")]
        assert len(en_voices) >= 2, "Should have at least 2 English voices"
        print(f"✓ Found {len(en_voices)} English voices")
        
    except AssertionError as e:
        print(f"❌ Test failed: {str(e)}")
        raise
    except Exception as e:
        print(f"❌ Error during voice selection test: {str(e)}")
        raise
    
    print("\n✓ Voice selection tests completed successfully")


async def main_menu():
    """Interactive main menu for testing Web Speech API functionality"""
    print("\n" + "="*50)
    print("MITRA WEB SPEECH API INTEGRATION TEST MENU")
    print("="*50)
    print("NOTE: Some functionality is simulated as Web Speech API")
    print("      requires a browser environment to fully function.")
    print("="*50)
    
    while True:
        print("\n" + "="*50)
        print("MITRA WEB SPEECH API TEST MENU")
        print("="*50)
        print("1. Run Basic Tests (Text-to-Speech & Voice Listing)")
        print("2. Test Speech Recognition (Simulated)")
        print("3. Test Voice Selection")
        print("0. Exit")
        
        choice = input("\nEnter your choice (0-3): ")
        
        try:
            if choice == '0':
                print("Exiting... Goodbye!")
                break
            elif choice == '1':
                await test_web_speech_service()
            elif choice == '2':
                await test_speech_recognition()
            elif choice == '3':
                await test_voice_selection()
            else:
                print("Invalid choice. Please try again.")
                
        except Exception as e:
            print(f"An error occurred: {str(e)}")
            import traceback
            traceback.print_exc()
            
            print("\nWould you like to continue to the main menu? (y/n)")
            if input().lower() != 'y':
                print("Exiting due to error.")
                break


if __name__ == "__main__":
    asyncio.run(main_menu())
