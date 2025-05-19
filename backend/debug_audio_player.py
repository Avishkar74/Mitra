"""Debug script for testing audio playback"""
import traceback
import sys
import os

def test_audio_file(filepath):
    """Test playing a specific audio file with detailed feedback"""
    print(f"\nTesting playback for: {filepath}")
    
    # Check if file exists
    if not os.path.exists(filepath):
        print(f"❌ File not found: {filepath}")
        return False
        
    # Check file size
    size = os.path.getsize(filepath)
    print(f"File size: {size} bytes")
    
    try:
        # Try to play using our utility
        from utils.audio_player import play_audio_with_feedback
        success = play_audio_with_feedback(filepath)
        print(f"\nAudio player returned: {success}")
        return success
    except Exception as e:
        print(f"\n❌ Error: {e}")
        traceback.print_exc()
        return False

# List of audio files to try
test_files = [
    'tts_test_output.mp3',
    'interactive_tts_output.mp3', 
    'ai_response.mp3',
    'tts_cleaned_markdown.mp3'
]

# Find any available audio file
print("Looking for available audio files...")
found = False

for file in test_files:
    if os.path.exists(file):
        found = True
        print(f"Found audio file: {file}")
        test_audio_file(file)
        break

if not found:
    print("No known audio files found. Looking for any MP3 or WAV file...")
    for file in os.listdir('.'):
        if file.endswith('.mp3') or file.endswith('.wav'):
            found = True
            test_audio_file(file)
            break

if not found:
    print("❌ No audio files found to test!")
