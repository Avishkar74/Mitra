import asyncio
import os
import base64
import json
import time
import re
import numpy as np
from scipy.io.wavfile import write, read
import sounddevice as sd
import soundfile as sf
from utils.voice import voice_service
from utils.voice_enhanced import enhanced_voice_service
from utils.gemini import GeminiService
from models.voice_enhanced import (
    EnhancedSpeechToTextRequest,
    CodeBlockRecognitionSettings,
    SpeechDiarizationSettings
)
import argparse
from colorama import init, Fore, Style

# Initialize colorama for cross-platform colored terminal output
init()

# Initialize AI service
gemini_service = GeminiService()

async def test_enhanced_voice_recognition():
    """Test the enhanced voice recognition features"""
    print(f"\n{Fore.CYAN}=== Testing Enhanced Voice Recognition ==={Style.RESET_ALL}")
    print(f"{Fore.YELLOW}This test will record your voice and demonstrate advanced recognition features.{Style.RESET_ALL}")
    
    # Choose test type
    print(f"\n{Fore.GREEN}Choose a test type:{Style.RESET_ALL}")
    print("1. Code block recognition")
    print("2. Speaker diarization")
    print("3. Programming language adaptation")
    print("4. All features combined")
    
    choice = input(f"{Fore.GREEN}Enter your choice (1-4): {Style.RESET_ALL}")
    
    # Set up recording duration
    duration = int(input(f"{Fore.GREEN}Enter recording duration in seconds (5-30): {Style.RESET_ALL}") or "10")
    duration = max(5, min(duration, 30))  # Limit between 5-30 seconds
    
    # Record audio
    audio_bytes = await record_audio(duration)
    if not audio_bytes:
        print(f"{Fore.RED}Error recording audio. Test aborted.{Style.RESET_ALL}")
        return
    
    # Encode audio for API
    audio_base64 = base64.b64encode(audio_bytes).decode('utf-8')
    
    # Configure request based on choice
    code_block_settings = None
    diarization_settings = None
    recognition_mode = "general"
    
    if choice == "1" or choice == "4":
        # Code block recognition
        code_block_settings = CodeBlockRecognitionSettings(
            enable=True,
            programming_languages=["python", "javascript", "typescript", "java"],
            format_code=True
        )
        recognition_mode = "code_focused"
    
    if choice == "2" or choice == "4":
        # Speaker diarization
        diarization_settings = SpeechDiarizationSettings(
            enable=True,
            min_speaker_count=1,
            max_speaker_count=3
        )
        if choice == "2":
            recognition_mode = "pair_programming"
    
    if choice == "3" or choice == "4":
        # Programming language adaptation
        recognition_mode = "code_focused"
        
    # Create the request
    request = EnhancedSpeechToTextRequest(
        audio_content=audio_base64,
        language_code="en-US",
        enable_ai_correction=True,
        auto_learn_corrections=True,
        recognition_mode=recognition_mode,
        code_block_recognition=code_block_settings,
        diarization=diarization_settings
    )
    
    print(f"\n{Fore.CYAN}Processing speech with enhanced recognition...{Style.RESET_ALL}")
      # Process with enhanced voice service
    start_time = time.time()
    result = await enhanced_voice_service.speech_to_text(request)
    processing_time = time.time() - start_time
    
    # Display results
    if result.success and result.results:
        print(f"\n{Fore.GREEN}Recognition successful in {processing_time:.2f} seconds!{Style.RESET_ALL}")
        
        for i, transcript_result in enumerate(result.results):
            print(f"\n{Fore.CYAN}Result #{i+1}:{Style.RESET_ALL}")
            print(f"{Fore.WHITE}Transcript: {transcript_result.transcript}{Style.RESET_ALL}")
            print(f"Confidence: {transcript_result.confidence:.2f}")
            
            # Display code blocks if present
            if transcript_result.code_blocks:
                print(f"\n{Fore.YELLOW}Detected Code Blocks:{Style.RESET_ALL}")
                for j, code_block in enumerate(transcript_result.code_blocks):
                    print(f"\n{Fore.GREEN}Code Block #{j+1}:{Style.RESET_ALL}")
                    print(f"Language: {code_block.language or 'unknown'}")
                    print(f"Confidence: {code_block.confidence:.2f}")
                    
                    # Display formatted code
                    print(f"{Fore.CYAN}```{code_block.language or ''}")
                    print(f"{code_block.formatted_code or code_block.code}")
                    print("```" + Style.RESET_ALL)
            
            # Display speaker segments if present
            if transcript_result.speaker_segments:
                print(f"\n{Fore.YELLOW}Speaker Diarization:{Style.RESET_ALL}")
                for j, segment in enumerate(transcript_result.speaker_segments):
                    print(f"\n{Fore.BLUE}{segment.speaker_id}:{Style.RESET_ALL} {segment.content}")
                    if segment.start_time_ms is not None and segment.end_time_ms is not None:
                        duration_sec = (segment.end_time_ms - segment.start_time_ms) / 1000
                        print(f"  {segment.start_time_ms/1000:.2f}s - {segment.end_time_ms/1000:.2f}s ({duration_sec:.2f}s)")
        
        # Show metadata
        if result.metadata:
            print(f"\n{Fore.CYAN}Metadata:{Style.RESET_ALL}")
            for key, value in result.metadata.items():
                print(f"  {key}: {value}")
    else:
        print(f"\n{Fore.RED}Recognition failed: {result.error}{Style.RESET_ALL}")

async def test_voice_service():
    """Test the original voice service functionality"""
    try:
        print(f"\n{Fore.CYAN}=== Testing Basic Voice Service ==={Style.RESET_ALL}")
        
        # Test text-to-speech
        print(f"\n{Fore.GREEN}Testing Text-to-Speech...{Style.RESET_ALL}")
        tts_result = await voice_service.text_to_speech(
            text="Hello! This is a test of the text-to-speech functionality in Mitra. How does my voice sound?",
            language_code="en-US",
            voice_name="en-US-Standard-F"
        )
        
        if tts_result["success"]:
            print(f"{Fore.GREEN}Text-to-Speech succeeded!{Style.RESET_ALL}")
            # Save the audio to a file
            output_file = "tts_test_output.mp3"
            with open(output_file, "wb") as audio_file:
                audio_file.write(base64.b64decode(tts_result["audio_content"]))
            print(f"Audio saved to {output_file}")            # Try to play the audio
            try:
                from utils.audio_player import play_audio_with_feedback
                play_audio_with_feedback(output_file)
            except Exception as e:
                print(f"Could not automatically play audio: {e}")
        else:
            print(f"{Fore.RED}Text-to-Speech failed: {tts_result.get('error')}{Style.RESET_ALL}")
        
        # Test listing voices
        print(f"\n{Fore.GREEN}Listing available voices...{Style.RESET_ALL}")
        voices_result = await voice_service.get_available_voices(language_code="en-US")
        
        if voices_result["success"]:
            print(f"{Fore.GREEN}Found {len(voices_result['voices'])} voices{Style.RESET_ALL}")
            print("First 5 available voices:")
            for i, voice in enumerate(voices_result["voices"][:5]):
                print(f"  {i+1}. {voice['name']} ({voice['gender']}, {voice['language_codes']})")
        else:
            print(f"{Fore.RED}Listing voices failed: {voices_result.get('error')}{Style.RESET_ALL}")
            
    except Exception as e:
        print(f"{Fore.RED}Error testing voice service: {str(e)}{Style.RESET_ALL}")

async def record_audio(duration=10):
    """
    Record audio from the microphone with enhanced features for technical explanations
    
    Args:
        duration: Recording duration in seconds
        
    Returns:
        Audio bytes
    """
    print(f"\n{Fore.CYAN}Recording audio...{Style.RESET_ALL}")
    print(f"Recording will automatically stop after {duration} seconds.")
    print(f"{Fore.YELLOW}TIP: When explaining technical concepts, speak clearly and at a moderate pace.{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}     For programming terms like 'for loop', 'i++', etc., emphasize them slightly.{Style.RESET_ALL}")
    
    fs = 16000  # Sample rate - must match what we tell Google STT
    channels = 1  # Mono audio
    
    # Before recording, print audio device info
    print(f"\n{Fore.CYAN}Audio device information:{Style.RESET_ALL}")
    devices = sd.query_devices()
    default_input = sd.default.device[0]
    print(f"Default input device: {devices[default_input]['name']}")
    
    # Check if microphone is detected
    if len(devices) == 0:
        print(f"{Fore.RED}Warning: No audio devices detected!{Style.RESET_ALL}")
    
    # Show a countdown before recording starts
    print(f"\n{Fore.GREEN}Starting in:{Style.RESET_ALL}")
    for i in range(3, 0, -1):
        print(f"{i}...")
        time.sleep(1)
    
    try:
        # Record audio
        print(f"\n{Fore.GREEN}Recording started... Please speak clearly.{Style.RESET_ALL}")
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
        print(f"{Fore.GREEN}Recording finished.{Style.RESET_ALL}")
        
        # Save as WAV file in the appropriate format for Google Speech-to-Text
        temp_wav = "temp_recording.wav"
        write(temp_wav, fs, recording)  
        
        # Check if the recording has actual content
        if np.max(np.abs(recording)) < 100:
            print(f"\n{Fore.RED}⚠️ WARNING: Very low audio levels detected. The microphone may not be working properly.{Style.RESET_ALL}")
        
        # Apply audio enhancements for better recognition of technical speech
        # Normalize audio to use full dynamic range - helps with recognition
        if np.max(np.abs(recording)) > 0:  # Avoid division by zero
            normalized = recording * (32767 / np.max(np.abs(recording)) * 0.7)
            recording = normalized.astype(np.int16)
            print(f"{Fore.GREEN}✅ Audio normalized to improve speech recognition{Style.RESET_ALL}")
        
        # Apply very gentle noise reduction if needed
        # This simple approach reduces background noise while preserving speech
        if np.mean(np.abs(recording)) > 10:  # Only if there's meaningful audio
            noise_floor = np.percentile(np.abs(recording), 10)  # Estimate noise floor
            noise_gate = noise_floor * 2  # Set noise gate just above the noise floor
            recording = np.where(np.abs(recording) < noise_gate, 0, recording)
            print(f"{Fore.GREEN}✅ Basic noise reduction applied{Style.RESET_ALL}")
        
        # Save the enhanced audio
        enhanced_temp_wav = "temp_enhanced_recording.wav"
        write(enhanced_temp_wav, fs, recording)
        
        # Read the file as bytes
        with open(enhanced_temp_wav, 'rb') as f:
            audio_bytes = f.read()
            
        print(f"{Fore.GREEN}Audio prepared for speech recognition.{Style.RESET_ALL}")
        return audio_bytes
        
    except Exception as e:
        print(f"{Fore.RED}Error recording audio: {str(e)}{Style.RESET_ALL}")
        return None

async def comparative_test():
    """Compare the original and enhanced voice recognition"""
    print(f"\n{Fore.CYAN}=== Comparative Voice Recognition Test ==={Style.RESET_ALL}")
    print(f"{Fore.YELLOW}This test will compare the original and enhanced voice recognition systems.{Style.RESET_ALL}")
    print("Please say something technical related to programming, such as explaining an algorithm or code snippet.")
    
    # Record audio
    duration = int(input(f"{Fore.GREEN}Enter recording duration in seconds (5-30): {Style.RESET_ALL}") or "10")
    duration = max(5, min(duration, 30))  # Limit between 5-30 seconds
    
    audio_bytes = await record_audio(duration)
    if not audio_bytes:
        print(f"{Fore.RED}Error recording audio. Test aborted.{Style.RESET_ALL}")
        return
    
    # Encode audio for API
    audio_base64 = base64.b64encode(audio_bytes).decode('utf-8')
    
    # Process with original voice service
    print(f"\n{Fore.CYAN}Processing with original voice recognition...{Style.RESET_ALL}")
    original_start_time = time.time()
    original_result = await voice_service.speech_to_text(
        audio_content=audio_bytes,
        language_code="en-US"
    )
    original_time = time.time() - original_start_time
    
    # Process with enhanced voice service
    print(f"\n{Fore.CYAN}Processing with enhanced voice recognition...{Style.RESET_ALL}")
    enhanced_start_time = time.time()
    enhanced_request = EnhancedSpeechToTextRequest(
        audio_content=audio_base64,
        language_code="en-US",
        enable_ai_correction=True,
        recognition_mode="code_focused",
        code_block_recognition=CodeBlockRecognitionSettings(
            enable=True,
            programming_languages=["python", "javascript"],
            format_code=True
        )    )
    enhanced_result = await enhanced_voice_service.speech_to_text(enhanced_request)
    enhanced_time = time.time() - enhanced_start_time
    
    # Display comparison
    print(f"\n{Fore.CYAN}=== Results Comparison ==={Style.RESET_ALL}")
    
    # Original results
    print(f"\n{Fore.YELLOW}Original Recognition ({original_time:.2f}s):{Style.RESET_ALL}")
    if original_result.get("success") and original_result.get("results"):
        original_transcript = original_result["results"][0]["transcript"]
        original_confidence = original_result["results"][0]["confidence"]
        print(f"Transcript: {original_transcript}")
        print(f"Confidence: {original_confidence:.2f}")
    else:
        print(f"{Fore.RED}Recognition failed: {original_result.get('error', 'Unknown error')}{Style.RESET_ALL}")
    
    # Enhanced results
    print(f"\n{Fore.YELLOW}Enhanced Recognition ({enhanced_time:.2f}s):{Style.RESET_ALL}")
    if enhanced_result.success and enhanced_result.results:
        enhanced_transcript = enhanced_result.results[0].transcript
        enhanced_confidence = enhanced_result.results[0].confidence
        print(f"Transcript: {enhanced_transcript}")
        print(f"Confidence: {enhanced_confidence:.2f}")
        
        # Display code blocks if present
        if enhanced_result.results[0].code_blocks:
            print(f"\n{Fore.GREEN}Detected Code Blocks:{Style.RESET_ALL}")
            for i, code_block in enumerate(enhanced_result.results[0].code_blocks):
                print(f"\n{Fore.CYAN}Code Block #{i+1}:{Style.RESET_ALL}")
                print(f"Language: {code_block.language or 'unknown'}")
                print(f"Confidence: {code_block.confidence:.2f}")
                
                # Display formatted code
                print(f"{Fore.CYAN}```{code_block.language or ''}")
                print(f"{code_block.formatted_code or code_block.code}")
                print("```" + Style.RESET_ALL)
    else:
        print(f"{Fore.RED}Recognition failed: {enhanced_result.error}{Style.RESET_ALL}")
    
    # Ask for user rating
    print(f"\n{Fore.CYAN}How would you rate the results?{Style.RESET_ALL}")
    print("1. Original was better")
    print("2. Enhanced was better")
    print("3. Both were similar")
    rating = input(f"{Fore.GREEN}Your rating (1-3): {Style.RESET_ALL}")
    
    # Store the feedback
    feedback_file = "voice_recognition_feedback.json"
    feedback = {
        "timestamp": time.time(),
        "original": {
            "transcript": original_result.get("results", [{}])[0].get("transcript", "") if original_result.get("success") else "",
            "confidence": original_result.get("results", [{}])[0].get("confidence", 0) if original_result.get("success") else 0,
            "processing_time": original_time
        },
        "enhanced": {
            "transcript": enhanced_result.results[0].transcript if enhanced_result.success and enhanced_result.results else "",
            "confidence": enhanced_result.results[0].confidence if enhanced_result.success and enhanced_result.results else 0,
            "processing_time": enhanced_time,
            "has_code_blocks": bool(enhanced_result.results[0].code_blocks) if enhanced_result.success and enhanced_result.results else False
        },
        "user_rating": rating,
        "original_audio_file": "temp_recording.wav",
        "enhanced_audio_file": "temp_enhanced_recording.wav"
    }
    
    try:
        # Load existing feedback if file exists
        existing_feedback = []
        if os.path.exists(feedback_file):
            with open(feedback_file, 'r') as f:
                existing_feedback = json.load(f)
        
        # Append new feedback
        existing_feedback.append(feedback)
        
        # Save feedback
        with open(feedback_file, 'w') as f:
            json.dump(existing_feedback, f, indent=2)
            
        print(f"{Fore.GREEN}Feedback saved to {feedback_file}{Style.RESET_ALL}")
    except Exception as e:
        print(f"{Fore.RED}Error saving feedback: {str(e)}{Style.RESET_ALL}")

async def test_markdown_handling():
    """Test the markdown handling capabilities in speech-to-text and text-to-speech"""
    print(f"\n{Fore.CYAN}=== Testing Markdown Handling ==={Style.RESET_ALL}")
    
    # Test text with markdown formatting
    markdown_text = """
# Voice Recognition with Markdown

Here's some **bold** text and *italic* text.

```python
def hello_world():
    print('Hello, World!')
```

- This is a bullet point
- With code `samples` inside

Check out how markdown formatting is handled!
"""

    print(f"{Fore.YELLOW}Original markdown text:{Style.RESET_ALL}")
    print("-" * 50)
    print(markdown_text)
    print("-" * 50)
    
    # Clean the markdown
    cleaned_text = enhanced_voice_service.clean_markdown_for_tts(markdown_text)
    
    print(f"\n{Fore.YELLOW}Cleaned text for TTS:{Style.RESET_ALL}")
    print("-" * 50)
    print(cleaned_text)
    print("-" * 50)
    
    # Test TTS with markdown cleaning
    print(f"\n{Fore.GREEN}Converting markdown to speech...{Style.RESET_ALL}")
    
    tts_result = await enhanced_voice_service.text_to_speech(
        text=markdown_text,
        language_code="en-US",
        voice_name="en-US-Standard-F",
        clean_markdown=True
    )
    
    if tts_result["success"]:
        # Save the audio
        output_file = "markdown_tts_test.mp3"
        with open(output_file, "wb") as audio_file:
            audio_file.write(base64.b64decode(tts_result["audio_content"]))
        print(f"{Fore.GREEN}Audio saved to {output_file}{Style.RESET_ALL}")        try:
            # Try to play the audio
            from utils.audio_player import play_audio_with_feedback
            print(f"{Fore.CYAN}Attempting to play audio...{Style.RESET_ALL}")
            play_audio_with_feedback(output_file)
        except Exception as e:
            print(f"{Fore.RED}Could not automatically play audio: {e}{Style.RESET_ALL}")
    else:
        print(f"{Fore.RED}Text-to-Speech failed: {tts_result.get('error')}{Style.RESET_ALL}")
    
    input(f"\n{Fore.GREEN}Press Enter to continue...{Style.RESET_ALL}")

async def interactive_menu():
    """Display an interactive menu for testing"""
    while True:
        print(f"\n{Fore.CYAN}=== Mitra Voice Integration Test Menu ==={Style.RESET_ALL}")
        print("1. Test Basic Voice Service")
        print("2. Test Enhanced Voice Recognition")
        print("3. Comparative Test (Original vs Enhanced)")
        print("4. Test Markdown Handling")
        print("5. Exit")
        
        choice = input(f"{Fore.GREEN}Enter your choice (1-5): {Style.RESET_ALL}")
        
        if choice == "1":
            await test_voice_service()
        elif choice == "2":
            await test_enhanced_voice_recognition()
        elif choice == "3":
            await comparative_test()
        elif choice == "4":
            await test_markdown_handling()
        elif choice == "5":
            print(f"{Fore.YELLOW}Exiting. Goodbye!{Style.RESET_ALL}")
            break
        else:
            print(f"{Fore.RED}Invalid choice. Please try again.{Style.RESET_ALL}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Test Mitra's Voice Integration")
    parser.add_argument('--mode', type=str, choices=['basic', 'enhanced', 'compare', 'interactive'],
                      default='interactive', help='Test mode')
    args = parser.parse_args()
    
    if args.mode == 'basic':
        asyncio.run(test_voice_service())
    elif args.mode == 'enhanced':
        asyncio.run(test_enhanced_voice_recognition())
    elif args.mode == 'compare':
        asyncio.run(comparative_test())
    else:  # interactive is default
        asyncio.run(interactive_menu())
