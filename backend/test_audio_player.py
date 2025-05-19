"""Test the audio player utility"""
import os
import sys
import time
from utils.audio_player import play_audio

def test_audio_playback(file_path=None):
    """Test audio playback with the new robust player"""
    print("=" * 50)
    print("AUDIO PLAYER TEST")
    print("=" * 50)
    
    if not file_path:
        # Look for existing MP3 files
        mp3_files = [f for f in os.listdir('.') if f.endswith('.mp3')]
        
        if not mp3_files:
            print("No MP3 files found in the current directory.")
            return
        
        print("Available audio files:")
        for i, file in enumerate(mp3_files):
            print(f"{i+1}. {file}")
            
        choice = input("\nSelect a file number to play (or press Enter for the first one): ")
        try:
            index = int(choice) - 1 if choice else 0
            if index < 0 or index >= len(mp3_files):
                index = 0
            file_path = mp3_files[index]
        except (ValueError, IndexError):
            file_path = mp3_files[0]
    
    print(f"\nTesting audio playback with file: {file_path}")
    
    print("\nAttempting to play with the robust audio player...")
    start_time = time.time()
    success = play_audio(file_path)
    elapsed = time.time() - start_time
    
    if success:
        print(f"✅ Audio playback initiated successfully in {elapsed:.2f}s")
    else:
        print("❌ Audio playback failed!")
        print("\nPossible issues:")
        print("1. No audio output device available")
        print("2. File format not supported")
        print("3. File path is incorrect")
        print("4. System permissions issue")
    
    print("\nTest completed!")

if __name__ == "__main__":
    # If a file path is provided as a command line argument, use it
    file_arg = sys.argv[1] if len(sys.argv) > 1 else None
    test_audio_playback(file_arg)
