"""Audio player utility for cross-platform audio playback"""
import os
import subprocess
import logging
import platform
from pathlib import Path

# Configure logger
logger = logging.getLogger(__name__)

def play_audio(file_path):
    """
    Play audio file with platform-specific commands
    
    Args:
        file_path: Path to the audio file
        
    Returns:
        bool: True if audio playback was initiated successfully, False otherwise
    """
    try:
        # Convert the file path to an absolute path
        abs_path = str(Path(file_path).resolve())
        logger.debug(f"Playing audio file: {abs_path}")
        system = platform.system()
        if system == "Windows":
            # Try multiple Windows methods in order of reliability
            try:
                # Method 1: Using os.startfile (most reliable on Windows)
                os.startfile(abs_path)
                logger.debug(f"Started playback with os.startfile: {abs_path}")
                return True
            except Exception as e:
                logger.debug(f"os.startfile failed: {str(e)}")
                
                # Method 2: Using direct shell command
                try:
                    cmd_command = f'start "" "{abs_path}"'
                    result = subprocess.run(cmd_command, shell=True, stderr=subprocess.PIPE)
                    
                    if result.returncode != 0:
                        # Alternative approach using PowerShell
                        ps_command = f'powershell -c "Invoke-Item \'{abs_path}\'"'
                        subprocess.run(ps_command, shell=True)
                        
                except Exception as e:
                    logger.warning(f"Command-line playback failed: {e}, trying fallback methods")
                    os.system(f'start "" "{abs_path}"')
                
        elif system == "Darwin":  # macOS
            subprocess.run(["afplay", abs_path])
            
        elif system == "Linux":
            # Try several common Linux audio players
            players = ["paplay", "aplay", "mpg123", "mplayer"]
            for player in players:
                try:
                    subprocess.run([player, abs_path], stderr=subprocess.PIPE)
                    break
                except (FileNotFoundError, subprocess.SubprocessError):
                    continue
            else:
                # If all direct players fail, try xdg-open
                subprocess.run(["xdg-open", abs_path])
                
        else:
            logger.error(f"Unsupported operating system: {system}")
            return False
            
        return True
        
    except Exception as e:
        logger.error(f"Error playing audio: {str(e)}", exc_info=True)
        return False

def play_audio_with_feedback(file_path):
    """
    Play audio file and provide user feedback about the process
    
    Args:
        file_path: Path to the audio file
        
    Returns:
        bool: True if audio playback was initiated successfully, False otherwise
    """
    print(f"\nAttempting to play audio file: {file_path}")
    
    # Check if file exists and has content
    if not os.path.exists(file_path):
        print(f"❌ File not found: {file_path}")
        return False
        
    file_size = os.path.getsize(file_path)
    if file_size == 0:
        print(f"❌ File exists but is empty (0 bytes): {file_path}")
        return False
        
    print(f"✅ File exists ({file_size} bytes)")
    
    # Try Windows-specific methods first if on Windows
    system = platform.system()
    if system == "Windows":
        try:
            # Use os.startfile for the most reliable way to open files on Windows
            print("Trying to play with os.startfile (most reliable Windows method)...")
            os.startfile(file_path)
            print("✅ Audio playback initiated with os.startfile")
            return True
        except Exception as e:
            print(f"os.startfile failed: {e}")
    
    # Fall back to the standard play_audio function
    success = play_audio(file_path)
    
    if success:
        print(f"✅ Audio playback initiated successfully")
        return True
    else:
        print(f"❌ Failed to play audio file")
        print("Possible solutions:")
        print("1. Make sure your system has working audio output")
        print("2. Try playing the file manually using your default media player")
        print(f"3. Check that the file format is supported: {file_path}")
        return False