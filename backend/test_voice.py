import asyncio
import os
import base64
import json
import time
import re  # Add regular expression support for pattern matching
import sounddevice as sd
import soundfile as sf
import numpy as np
from scipy.io.wavfile import write
from utils.voice import voice_service
from utils.gemini import GeminiService

# Initialize AI service for full interaction testing
gemini_service = GeminiService()

async def test_voice_service():
    """Test the voice service functionality"""
    try:
        print("Testing Text-to-Speech...")
        # Test text-to-speech
        tts_result = await voice_service.text_to_speech(
            text="Hello! This is a test of the text-to-speech functionality in Mitra. How does my voice sound?",
            language_code="en-US",
            voice_name="en-US-Standard-F"
        )
        
        if tts_result["success"]:
            print("Text-to-Speech succeeded!")
            # Save the audio to a file
            output_file = "tts_test_output.mp3"
            with open(output_file, "wb") as audio_file:
                audio_file.write(base64.b64decode(tts_result["audio_content"]))
            print(f"Audio saved to {output_file}")
        else:
            print(f"Text-to-Speech failed: {tts_result.get('error')}")
        
        print("\nListing available voices...")
        # Test listing voices
        voices_result = await voice_service.get_available_voices(language_code="en-US")
        
        if voices_result["success"]:
            print(f"Found {len(voices_result['voices'])} voices")
            print("First 5 available voices:")
            for i, voice in enumerate(voices_result["voices"][:5]):
                print(f"  {i+1}. {voice['name']} ({voice['gender']}, {voice['language_codes']})")
        else:
            print(f"Listing voices failed: {voices_result.get('error')}")
            
    except Exception as e:
        print(f"Error testing voice service: {str(e)}")


async def interactive_tts_test():
    """Interactive test for text-to-speech conversion"""
    print("\n=== Interactive Text-to-Speech Test ===")
    
    # Get available voices
    voices_result = await voice_service.get_available_voices(language_code="en-US")
    if not voices_result["success"]:
        print("Could not retrieve voices. Defaulting to en-US-Standard-C")
        voice_name = "en-US-Standard-C"
    else:
        print("\nAvailable voices:")
        voices = voices_result["voices"][:10]  # Show first 10 voices
        for i, voice in enumerate(voices):
            print(f"  {i+1}. {voice['name']} ({voice['gender']})")
        
        # Let user select a voice
        selection = input("\nSelect a voice number (or press Enter for default): ")
        if selection and selection.isdigit() and 0 < int(selection) <= len(voices):
            voice_name = voices[int(selection)-1]["name"]
        else:
            voice_name = "en-US-Standard-C"
    
    # Let user input text
    text = input("\nEnter text to convert to speech: ")
    if not text:
        text = "Hello! This is a test of the text-to-speech functionality in Mitra."
    
    # Let user choose speaking rate
    rate_input = input("\nEnter speaking rate (0.5-2.0, default=1.0): ")
    try:
        speaking_rate = float(rate_input) if rate_input else 1.0
    except ValueError:
        speaking_rate = 1.0
    
    print(f"\nConverting text to speech using voice {voice_name}...")
    tts_result = await voice_service.text_to_speech(
        text=text,
        language_code="en-US",
        voice_name=voice_name,
        speaking_rate=speaking_rate
    )
    
    if tts_result["success"]:
        # Save and play the audio
        output_file = "interactive_tts_output.mp3"
        with open(output_file, "wb") as audio_file:
            audio_file.write(base64.b64decode(tts_result["audio_content"]))
        print(f"Audio saved to {output_file}")        # Try to play the audio
        try:
            from utils.audio_player import play_audio_with_feedback
            play_audio_with_feedback(output_file)
        except Exception as e:
            print(f"Could not automatically play audio: {e}")
    else:
        print(f"Text-to-Speech failed: {tts_result.get('error')}")


async def record_audio(duration=5):
    """Record audio from the microphone with enhanced features for technical explanations"""
    print(f"\nRecording audio... Speak into your microphone.")
    print(f"Recording will automatically stop after {duration} seconds.")
    print(f"TIP: When explaining technical concepts, speak clearly and at a moderate pace.")
    print(f"     For programming terms like 'for loop', 'i++', etc., emphasize them slightly.")
    
    fs = 16000  # Sample rate - must match what we tell Google STT
    channels = 1  # Mono audio
    
    # Before recording, print audio device info
    print("\nAudio device information:")
    devices = sd.query_devices()
    default_input = sd.default.device[0]
    print(f"Default input device: {devices[default_input]['name']}")
    
    # Check if microphone is detected
    if len(devices) == 0:
        print("Warning: No audio devices detected!")
    
    # Show a countdown before recording starts
    print("\nStarting in:")
    for i in range(3, 0, -1):
        print(f"{i}...")
        time.sleep(1)
    
    try:
        # Record audio
        print("\nRecording started... Please speak clearly.")
        print("=" * 50)
        
        # Create a callback to monitor audio levels
        volume_norm = 0
        
        def audio_callback(indata, frames, time, status):
            nonlocal volume_norm
            volume_norm = np.linalg.norm(indata) * 10
            volume_bar = "█" * int(volume_norm)
            print(f"Volume: {volume_bar}", end="\r")
            
        # Start recording
        recording = sd.rec(int(fs * duration), samplerate=fs, channels=channels, dtype='int16', blocking=False)
        
        # Show a progress indicator with volume level
        start_time = time.time()
        with sd.InputStream(callback=audio_callback, channels=channels, samplerate=fs):
            while (time.time() - start_time) < duration:
                remaining = duration - int(time.time() - start_time)
                print(f"Recording: {duration - remaining}/{duration} sec | Vol: {'█' * int(volume_norm)}", end="\r")
                time.sleep(0.1)
        
        sd.wait()  # Ensure recording is complete
        print("\n" + "=" * 50)
        print("Recording finished.")
        
        # Save as WAV file in the appropriate format for Google Speech-to-Text
        temp_wav = "temp_recording.wav"
        write(temp_wav, fs, recording)  
        
        # Check if the recording has actual content
        if np.max(np.abs(recording)) < 100:
            print("\n⚠️ WARNING: Very low audio levels detected. The microphone may not be working properly.")
          # Apply audio enhancements for better recognition of technical speech
        # Normalize audio to use full dynamic range - helps with recognition
        if np.max(np.abs(recording)) > 0:  # Avoid division by zero
            # Use a gentler normalization factor (0.6 instead of 0.7) for clearer speech
            normalized = recording * (32767 / np.max(np.abs(recording)) * 0.6)
            recording = normalized.astype(np.int16)
            print("✅ Audio normalized to improve speech recognition")
        
        # Apply very gentle noise reduction if needed - with more conservative settings
        if np.mean(np.abs(recording)) > 10:  # Only if there's meaningful audio
            # Use a gentler noise floor estimate
            noise_floor = np.percentile(np.abs(recording), 5)  # Lower percentile for less aggressive gating
            noise_gate = noise_floor * 1.5  # Lower multiplier for less aggressive gating
            recording = np.where(np.abs(recording) < noise_gate, 0, recording)
            print("✅ Basic noise reduction applied (gentle settings)")
        
        # Save the enhanced audio
        enhanced_temp_wav = "temp_enhanced_recording.wav"
        write(enhanced_temp_wav, fs, recording)
        
        # Read the file as bytes
        with open(enhanced_temp_wav, 'rb') as f:
            audio_bytes = f.read()
        
        # Print the audio file size as a simple check
        print(f"Audio file size: {len(audio_bytes)} bytes")
          # Keep a copy for debugging - both original and enhanced
        import shutil
        shutil.copy(temp_wav, "last_recording_raw.wav")
        shutil.copy(enhanced_temp_wav, "last_recording.wav")
        print("✅ Raw recording saved to last_recording_raw.wav")
        print("✅ Enhanced recording saved to last_recording.wav")
        
        # For debugging, save a description of any processing applied
        with open("recording_debug_info.txt", "w") as f:
            f.write(f"Audio recording debug info:\n")
            f.write(f"- Duration: {duration} seconds\n")
            f.write(f"- Sample rate: {fs} Hz\n")
            f.write(f"- Max amplitude (raw): {np.max(np.abs(recording))}\n")
            f.write(f"- Normalization applied: Yes (factor: 0.6)\n")
            f.write(f"- Noise reduction applied: Yes (threshold: noise_floor * 1.5)\n")
            f.write(f"- File size: {len(audio_bytes)} bytes\n")
        print("✅ Debug information saved to recording_debug_info.txt")
        
        # Don't remove temp files during debugging
        # os.remove(temp_wav)
        # os.remove(enhanced_temp_wav)
        
        return audio_bytes
        
    except Exception as e:
        print(f"Error during recording: {str(e)}")
        import traceback
        print(traceback.format_exc())
        raise


async def interactive_stt_test():
    """Interactive test for speech-to-text conversion"""
    print("\n=== Interactive Speech-to-Text Test ===")
    print("This test will record your voice and convert it to text.")
    
    try:
        # Allow user to choose recording duration
        duration_input = input("\nEnter recording duration in seconds (default: 5): ")
        try:
            duration = int(duration_input) if duration_input else 5
            if duration < 1 or duration > 60:
                print("Duration must be between 1 and 60 seconds. Using default of 5 seconds.")
                duration = 5
        except ValueError:
            print("Invalid input. Using default duration of 5 seconds.")
            duration = 5
            
        # Allow user to choose language
        print("\nAvailable languages:")
        languages = [
            ("en-US", "English (United States)"),
            ("en-GB", "English (United Kingdom)"),
            ("es-ES", "Spanish (Spain)"),
            ("fr-FR", "French (France)"),
            ("de-DE", "German (Germany)"),
            ("ja-JP", "Japanese (Japan)"),
            ("zh-CN", "Chinese (Simplified)"),
        ]
        
        for i, (code, name) in enumerate(languages):
            print(f"  {i+1}. {name} ({code})")
            
        lang_choice = input("\nSelect language number (default: 1 - English US): ")
        try:
            lang_idx = int(lang_choice) - 1 if lang_choice else 0
            if lang_idx < 0 or lang_idx >= len(languages):
                lang_idx = 0
        except ValueError:
            lang_idx = 0
            
        language_code = languages[lang_idx][0]
        print(f"Using language: {languages[lang_idx][1]} ({language_code})")
        
        # Record audio with the specified duration
        audio_bytes = await record_audio(duration)
        
        # Save a copy of the audio for debugging
        debug_file = "last_stt_recording.wav"
        with open(debug_file, "wb") as f:
            f.write(audio_bytes)
        print(f"A copy of the recording saved to {debug_file} for debugging")
        
        # Ask if user wants to use AI correction for technical terms
        use_ai = input("\nUse AI correction for technical programming terms? (y/n, default=y): ").lower() != 'n'
        
        print("\nConverting speech to text...")
        stt_result = await voice_service.speech_to_text(
            audio_content=audio_bytes,
            language_code=language_code
        )
        
        # If AI correction is requested and we have a valid result
        if use_ai and stt_result["success"] and stt_result["results"]:
            print("\nApplying AI correction for technical terms...")
            # We'll apply the correction directly here for the test
            from utils.gemini import GeminiService
            gemini = GeminiService()
            
            best_transcript = stt_result["results"][0]["transcript"]
            confidence = stt_result["results"][0]["confidence"]
            
            corrected = await gemini.correct_stt_output(best_transcript, confidence)
            
            if corrected.get("was_corrected"):
                # Add the AI-corrected result to the beginning
                stt_result["results"].insert(0, {
                    "transcript": corrected["transcript"],
                    "confidence": corrected["confidence"],
                    "ai_corrected": True,
                    "original_transcript": best_transcript
                })
                stt_result["ai_correction_applied"] = True
        
        if stt_result["success"] and stt_result["results"]:
            print("\nTranscription results:")
            
            # Check if we have at least one result
            if stt_result["results"]:
                # Save the best transcript to a file
                best_transcript = stt_result["results"][0]['transcript']
                best_confidence = stt_result["results"][0]['confidence']
                
                with open("last_transcription.txt", "w") as f:
                    f.write(f"Transcription: {best_transcript}\nConfidence: {best_confidence:.2f}")
                    if stt_result.get("ai_correction_applied"):
                        f.write("\nAI correction was applied for technical terms")
                
                # Check if the first result is AI-corrected
                if stt_result.get("ai_correction_applied") or stt_result["results"][0].get("ai_corrected"):
                    print("\n" + "="*50)
                    print("🤖 AI-CORRECTED PROGRAMMING TRANSCRIPTION:")
                    print("="*50)
                    color = "\033[1;95m"  # Bright purple and bold
                    reset = "\033[0m"
                    print(f"{color}{best_transcript}{reset}")
                    print(f"Confidence: {best_confidence:.2f}")
                    if "original_transcript" in stt_result["results"][0]:
                        orig = stt_result["results"][0]["original_transcript"]
                        print(f"Original: {orig}")
                    print("-"*50)
                    print("Other recognition results:")
                # If the first result is a combined transcript, highlight it
                elif len(stt_result["results"]) > 1 and " " in best_transcript:
                    print("\n" + "="*50)
                    print("🔍 COMBINED TRANSCRIPTION:")
                    print("="*50)
                    color = "\033[1;96m"  # Bright cyan and bold
                    reset = "\033[0m"
                    print(f"{color}{best_transcript}{reset}")
                    print(f"Combined confidence: {best_confidence:.2f}")
                    print("-"*50)
                    print("Individual segments:")
            
            # Display all results
            for i, result in enumerate(stt_result["results"]):
                # Skip AI-corrected result in the detailed list if it's already shown above
                if i == 0 and result.get("ai_corrected"):
                    continue
                
                transcript = result['transcript']
                confidence = result['confidence']
                
                # Color coding based on confidence (if terminal supports it)
                color = ""
                reset = ""
                if result.get("ai_corrected"):
                    color = "\033[1;95m"  # Bright purple and bold for AI
                    reset = "\033[0m"
                    print(f"Result {i+1}: {color}{transcript}{reset} (AI-corrected, Confidence: {confidence:.2f})")
                elif confidence > 0.8:
                    color = "\033[92m"  # Green
                    reset = "\033[0m"
                    print(f"Result {i+1}: {color}{transcript}{reset} (Confidence: {confidence:.2f})")
                elif confidence > 0.5:
                    color = "\033[93m"  # Yellow
                    reset = "\033[0m"
                    print(f"Result {i+1}: {color}{transcript}{reset} (Confidence: {confidence:.2f})")
                else:
                    color = "\033[91m"  # Red
                    reset = "\033[0m"
                    print(f"Result {i+1}: {color}{transcript}{reset} (Confidence: {confidence:.2f})")
                
            print("Transcription saved to last_transcription.txt")
        else:
            error_msg = stt_result.get('error', 'No speech detected')
            print(f"\nSpeech-to-Text failed or no speech detected: {error_msg}")
            print("\nPossible issues:")
            print("1. No speech was detected in the recording")
            print("2. Microphone is not properly configured")
            print("3. Background noise interfered with speech recognition")
            print("4. Audio volume was too low")
            
        # Ask if user wants to try again
        retry = input("\nDo you want to try again? (y/n): ").lower()
        if retry == 'y':
            await interactive_stt_test()
            
    except Exception as e:
        print(f"Error in speech-to-text test: {str(e)}")
        import traceback
        print(traceback.format_exc())


async def interactive_full_conversation():
    """Test the full voice interaction flow (speech to text to AI to speech)"""
    print("\n=== Interactive Voice Conversation Test ===")
    print("This test will record your voice, convert it to text,")
    print("process it with the AI, and convert the AI response back to speech.")
      # Helper function to clean markdown for speech synthesis
    def clean_markdown_for_tts(text):
        """Remove markdown formatting that would be spoken literally by TTS"""
        import re
        # Remove bold/italic markers
        text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)  # Bold
        text = re.sub(r'\*(.*?)\*', r'\1', text)      # Italic - Fixed missing text parameter
        # Remove backticks for code
        text = re.sub(r'`(.*?)`', r'\1', text)        # Inline code
        # Remove markdown links and keep just the text
        text = re.sub(r'\[(.*?)\]\(.*?\)', r'\1', text)
        # Clean up any other markdown elements as needed
        return text
    
    try:
        # Allow user to choose recording duration
        duration_input = input("\nEnter recording duration in seconds (default: 5): ")
        try:
            duration = int(duration_input) if duration_input else 5
            if duration < 1 or duration > 60:
                print("Duration must be between 1 and 60 seconds. Using default of 5 seconds.")
                duration = 5
        except ValueError:
            print("Invalid input. Using default duration of 5 seconds.")
            duration = 5
              # Record audio with the specified duration
        audio_bytes = await record_audio(duration)
        
        # Ask if user wants to use AI correction for technical terms
        use_ai = input("\nUse AI correction for technical programming terms? (y/n, default=y): ").lower() != 'n'
        
        print("\nConverting speech to text...")
        stt_result = await voice_service.speech_to_text(
            audio_content=audio_bytes,
            language_code="en-US"
        )
        
        if not stt_result["success"] or not stt_result["results"]:
            print(f"Speech-to-Text failed: {stt_result.get('error', 'No transcription results')}")
            return
        
        # Get the transcribed text
        raw_message = stt_result["results"][0]["transcript"]
        
        # Apply AI correction if requested
        if use_ai:
            print("\nApplying AI correction for technical terms...")
            corrected = await gemini_service.correct_stt_output(raw_message, stt_result["results"][0]["confidence"])
            
            if corrected.get("was_corrected"):
                user_message = corrected["transcript"]
                print(f"\nOriginal: {raw_message}")
                print(f"AI-corrected: {user_message}")
            else:
                user_message = raw_message
                print(f"\nNo corrections needed. You said: {user_message}")
        else:
            user_message = raw_message
            print(f"\nYou said: {user_message}")
        
        # Process with AI
        print("\nGetting AI response...")
        ai_response = await gemini_service.answer_question(
            question=user_message,
            question_id=None  # No specific question ID for this test
        )
        
        print(f"\nAI response: {ai_response}")
        
        # Clean the AI response for text-to-speech
        cleaned_response = clean_markdown_for_tts(ai_response)
        print("\nCleaned response for TTS (markdown formatting removed):")
        if cleaned_response != ai_response:
            print(f"Original response had markdown that was removed")
          # Convert AI response to speech
        print("\nConverting AI response to speech...")
        tts_result = await voice_service.text_to_speech(
            text=cleaned_response,  # Use the cleaned response without markdown
            language_code="en-US"
        )
        
        if tts_result["success"]:
            # Save and play the audio - use a temporary file name to avoid permission issues
            import tempfile
            import os
            
            # Create a temporary unique filename
            temp_dir = tempfile.gettempdir()
            output_file = os.path.join(temp_dir, f"ai_response_{int(time.time())}.mp3")
            
            try:
                with open(output_file, "wb") as audio_file:
                    audio_file.write(base64.b64decode(tts_result["audio_content"]))
                print(f"Audio saved to {output_file}")            # Try to play the audio
            except PermissionError:
                # Fallback to a different location if permission denied
                output_file = os.path.join(os.path.dirname(__file__), f"ai_response_new.mp3")
                with open(output_file, "wb") as audio_file:
                    audio_file.write(base64.b64decode(tts_result["audio_content"]))
                print(f"Audio saved to {output_file} (fallback location)")   # Try to play the audio
            try:
                from utils.audio_player import play_audio_with_feedback
                print("Playing AI response...")
                play_audio_with_feedback(output_file)
            except Exception as e:
                print(f"Could not automatically play audio: {e}")
        else:
            print(f"Text-to-Speech failed: {tts_result.get('error')}")
    
    except Exception as e:
        print(f"Error in full conversation test: {str(e)}")


async def check_microphone():
    """Test microphone setup and return status"""
    try:
        print("Testing microphone setup...")
        devices = sd.query_devices()
        
        # Find input devices (microphones)
        mics = [d for d in devices if d['max_input_channels'] > 0]
        
        if not mics:
            print("⚠️ No microphones detected! Speech-to-text will not work.")
            return False
            
        default_device = sd.default.device[0]  # Input device
        device_info = devices[default_device]
        print(f"Default microphone: {device_info['name']}")
        
        # Try to record a quick sample to verify the microphone works
        print("Recording a quick test sample...")
        fs = 16000
        test_duration = 1  # 1 second test
        recording = sd.rec(int(fs * test_duration), samplerate=fs, channels=1, dtype='int16', blocking=True)
        
        # Check if recording has any significant data
        max_amplitude = np.max(np.abs(recording))
        print(f"Maximum amplitude detected: {max_amplitude}")
        
        if max_amplitude < 50:
            print("⚠️ Very low audio levels detected. Please check your microphone.")
            print("   Try speaking louder or adjusting your microphone settings.")
            return False
            
        print("✅ Microphone test successful.")
        return True
        
    except Exception as e:
        print(f"⚠️ Microphone test failed: {str(e)}")
        return False


async def check_google_credentials():
    """Check if Google credentials are properly set up"""
    try:
        creds_path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
        if not creds_path:
            print("⚠️ GOOGLE_APPLICATION_CREDENTIALS environment variable not set.")
            return False
            
        if not os.path.exists(creds_path):
            print(f"⚠️ Google credentials file not found at: {creds_path}")
            return False
            
        # Check if the credentials file is valid JSON
        try:
            with open(creds_path, 'r') as f:
                import json
                json.load(f)
                
            print(f"✅ Google Cloud credentials found at: {creds_path}")
            return True
        except json.JSONDecodeError:
            print(f"⚠️ Invalid JSON in credentials file: {creds_path}")
            return False
            
    except Exception as e:
        print(f"⚠️ Error checking Google credentials: {str(e)}")
        return False


async def system_diagnostics():
    """Run system diagnostics for voice integration"""
    print("\n=== SYSTEM DIAGNOSTICS ===")
    # Check Google credentials
    has_valid_creds = await check_google_credentials()
    
    # Check microphone
    has_working_mic = await check_microphone()
    
    # Check Python dependencies
    print("\nChecking required packages:")
    # Define packages with their correct import names
    package_imports = {
        "sounddevice": "sounddevice",
        "soundfile": "soundfile", 
        "scipy": "scipy", 
        "numpy": "numpy",
        "google-cloud-speech": "google.cloud.speech",
        "google-cloud-texttospeech": "google.cloud.texttospeech"
    }
    
    all_packages_installed = True
    for package, import_name in package_imports.items():
        try:
            import importlib
            importlib.import_module(import_name)
            print(f"✅ {package} is installed")
        except ImportError:
            print(f"❌ {package} is NOT installed")
            all_packages_installed = False
    
    # Summary
    print("\nDiagnostics Summary:")
    print(f"- Google Cloud credentials: {'✅ Available' if has_valid_creds else '❌ Missing/Invalid'}")
    print(f"- Working microphone: {'✅ Detected' if has_working_mic else '❌ Issues detected'}")
    print(f"- Required packages: {'✅ All installed' if all_packages_installed else '❌ Some missing'}")
    
    if not (has_valid_creds and has_working_mic and all_packages_installed):
        print("\n⚠️ Some issues were detected that may affect voice functionality.")
        print("Please address these issues before proceeding with voice testing.")
    else:
        print("\n✅ All systems ready for voice testing!")


async def main_menu():
    """Interactive main menu for testing voice functionality"""
    print("\n" + "="*50)
    print("MITRA VOICE INTEGRATION TEST MENU")
    print("="*50)
    
    # Run initial diagnostics
    await system_diagnostics()
    
    while True:
        print("\n" + "="*50)
        print("MITRA VOICE INTEGRATION TEST MENU")
        print("="*50)
        print("1. Run Basic Tests (Text-to-Speech & Voice Listing)")
        print("2. Interactive Text-to-Speech Test")
        print("3. Interactive Speech-to-Text Test")
        print("4. Full Voice Conversation Test")
        print("5. Run System Diagnostics")
        print("6. Test Markdown Cleaning for TTS")
        print("0. Exit")
        
        choice = input("\nEnter your choice (0-6): ")
        
        try:
            if choice == '0':
                print("Exiting... Goodbye!")
                break
            elif choice == '1':
                await test_voice_service()
            elif choice == '2':
                await interactive_tts_test()
            elif choice == '3':
                await interactive_stt_test()
            elif choice == '4':
                await interactive_full_conversation()
            elif choice == '5':
                await system_diagnostics()
            elif choice == '6':
                await test_markdown_cleaning()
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
    # Set the GOOGLE_APPLICATION_CREDENTIALS environment variable
    if not os.environ.get("GOOGLE_APPLICATION_CREDENTIALS"):
        # Try to find the credentials file with absolute paths
        script_dir = os.path.dirname(os.path.abspath(__file__))
        parent_dir = os.path.dirname(script_dir)
        
        # Check multiple possible locations
        possible_paths = [
            os.path.join(parent_dir, "key.json"),  # Parent directory
            os.path.join(script_dir, "key.json"),   # Current directory
            os.path.abspath("../key.json"),        # Relative to working directory
            os.path.abspath("key.json"),           # In working directory
        ]
        
        found = False
        for path in possible_paths:
            if os.path.exists(path):
                os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = path
                print(f"Found Google Cloud credentials at: {path}")
                found = True
                break
                
        if not found:
            print("Warning: Google Cloud credentials not found! Looked in:")
            for path in possible_paths:
                print(f"  - {path}")
    
    # Run the interactive menu
    asyncio.run(main_menu())

async def test_markdown_cleaning():
    """Test the markdown cleaning for TTS"""
    print("\n=== Testing Markdown Cleaning for TTS ===")
    
    # Test text with markdown formatting
    markdown_text = """
# This is a heading

Here's some **bold** and *italic* text.

```python
def hello_world():
    print('Hello, World!')
```

- Bullet point 1
- Bullet point 2

1. Numbered item 1
2. Numbered item 2

Check out [this link](https://example.com)

And some `inline code` here.
"""

    print("Original markdown text:")
    print("-" * 50)
    print(markdown_text)
    print("-" * 50)
      # Define a simple markdown cleaning function for this test
    def clean_markdown_for_tts(text):
        """Remove markdown formatting that would be spoken literally by TTS"""
        import re
        # Remove bold/italic markers
        text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)  # Bold
        text = re.sub(r'\*(.*?)\*', r'\1', text)      # Italic
        # Remove backticks for code
        text = re.sub(r'`(.*?)`', r'\1', text)        # Inline code
        text = re.sub(r'```.*?```', '', text, flags=re.DOTALL)  # Code blocks
        # Remove markdown links and keep just the text
        text = re.sub(r'\[(.*?)\]\(.*?\)', r'\1', text)
        # Remove headings
        text = re.sub(r'^#+\s*', '', text, flags=re.MULTILINE)
        # Remove list markers
        text = re.sub(r'^[-*+]\s+', '', text, flags=re.MULTILINE)
        text = re.sub(r'^\d+\.\s+', '', text, flags=re.MULTILINE)
        # Clean up extra whitespace
        text = re.sub(r'\n\s*\n', '\n\n', text)
        text = text.strip()
        return text
    
    # Clean the markdown
    cleaned_text = clean_markdown_for_tts(markdown_text)
    
    print("\nCleaned text for TTS:")
    print("-" * 50)
    print(cleaned_text)
    print("-" * 50)
    
    # Test TTS with both original and cleaned markdown
    print("\nGenerating TTS for both original and cleaned text...")
      # Generate TTS with original text (without cleaning)
    original_tts_start = time.time()
    original_tts = await voice_service.text_to_speech(
        text=markdown_text,
        language_code="en-US",
        voice_name="en-US-Standard-F"
    )
    original_tts_time = time.time() - original_tts_start
    
    # Generate TTS with cleaned text
    cleaned_tts_start = time.time()
    cleaned_tts = await voice_service.text_to_speech(
        text=cleaned_text,
        language_code="en-US",
        voice_name="en-US-Standard-F"
    )
    cleaned_tts_time = time.time() - cleaned_tts_start
    
    # Save and play the results
    if original_tts["success"] and cleaned_tts["success"]:
        # Save the original TTS        original_file = "tts_original_markdown.mp3"
        with open(original_file, "wb") as audio_file:
            audio_file.write(base64.b64decode(original_tts["audio_content"]))
        
        # Save the cleaned TTS
        cleaned_file = "tts_cleaned_markdown.mp3"
        with open(cleaned_file, "wb") as audio_file:
            audio_file.write(base64.b64decode(cleaned_tts["audio_content"]))
        print(f"Original TTS saved to {original_file} (generated in {original_tts_time:.2f}s)")
        print(f"Cleaned TTS saved to {cleaned_file} (generated in {cleaned_tts_time:.2f}s)")
        print("\nListen to both files to compare the difference!")
        
        try:
            from utils.audio_player import play_audio_with_feedback
            if play_audio_with_feedback(cleaned_file):
                print("Playing cleaned audio file...")
            else:
                print("Failed to play audio file. Check if your system has audio playback capability.")
        except Exception as e:
            print(f"Could not automatically play audio: {e}")
    else:
        if not original_tts["success"]:
            print(f"Error generating original TTS: {original_tts.get('error')}")
        if not cleaned_tts["success"]:
            print(f"Error generating cleaned TTS: {cleaned_tts.get('error')}")
