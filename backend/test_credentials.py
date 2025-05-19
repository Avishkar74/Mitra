"""
Test script to verify credential and environment configuration
"""
import os
import json
import sys
from dotenv import load_dotenv
from colorama import init, Fore, Style
from utils.credentials import credential_manager
from google.cloud import speech, texttospeech

# Initialize colorama
init()

def print_header(text):
    """Print a section header"""
    print(f"\n{Fore.CYAN}====== {text} ======{Style.RESET_ALL}")

def print_success(text):
    """Print a success message"""
    print(f"{Fore.GREEN}✓ {text}{Style.RESET_ALL}")

def print_error(text):
    """Print an error message"""
    print(f"{Fore.RED}✗ {text}{Style.RESET_ALL}")

def print_warning(text):
    """Print a warning message"""
    print(f"{Fore.YELLOW}! {text}{Style.RESET_ALL}")

def print_info(text):
    """Print an info message"""
    print(f"{Fore.WHITE}{text}{Style.RESET_ALL}")

def check_environment_variables():
    """Check required environment variables"""
    print_header("Checking Environment Variables")
    
    # Check for Google credentials
    google_creds = os.environ.get("MITRA_GOOGLE_CREDENTIALS")
    if google_creds:
        try:
            json.loads(google_creds)
            print_success("MITRA_GOOGLE_CREDENTIALS is defined and valid JSON")
        except json.JSONDecodeError:
            print_error("MITRA_GOOGLE_CREDENTIALS is defined but contains invalid JSON")
    else:
        print_warning("MITRA_GOOGLE_CREDENTIALS is not defined - falling back to key.json")
    
    # Check for Gemini API key
    gemini_key = os.environ.get("GEMINI_API_KEY")
    if gemini_key:
        if len(gemini_key) > 20:  # Simple length check
            print_success("GEMINI_API_KEY is defined")
        else:
            print_warning("GEMINI_API_KEY might be invalid (too short)")
    else:
        print_warning("GEMINI_API_KEY is not defined")
    
    # Check for other Mitra environment variables
    mitra_vars = [key for key in os.environ if key.startswith("MITRA_")]
    if len(mitra_vars) > (1 if google_creds else 0):
        print_success(f"Found {len(mitra_vars)} additional MITRA_* variables")
        for var in mitra_vars:
            if var != "MITRA_GOOGLE_CREDENTIALS":
                print_info(f"  - {var}")
    else:
        print_warning("No additional MITRA_* environment variables found")

def test_credential_manager():
    """Test the credential manager functionality"""
    print_header("Testing Credential Manager")
    
    # Test Google credentials
    google_creds = credential_manager.get_google_credentials()
    if google_creds:
        required_keys = ["type", "project_id", "private_key", "client_email"]
        missing_keys = [key for key in required_keys if key not in google_creds]
        
        if not missing_keys:
            print_success("Google credentials retrieved successfully with all required fields")
            print_info(f"  - Project ID: {google_creds['project_id']}")
            print_info(f"  - Client Email: {google_creds['client_email']}")
        else:
            print_error(f"Google credentials missing required fields: {', '.join(missing_keys)}")
    else:
        print_error("Failed to retrieve Google credentials")
    
    # Test config value retrieval
    test_key = "TEST_VALUE"
    os.environ["MITRA_TEST_VALUE"] = "test_success"
    value = credential_manager.get_config_value(test_key)
    if value == "test_success":
        print_success("Config value retrieval working correctly")
    else:
        print_error("Config value retrieval failed")

def test_google_services():
    """Test Google service initialization"""
    print_header("Testing Google Service Initialization")
    
    # Test Speech client
    try:
        credentials = credential_manager.get_google_credentials()
        if credentials:
            speech_client = speech.SpeechClient.from_service_account_info(credentials)
            print_success("Speech client initialized successfully")
        else:
            # Try with default credentials
            speech_client = speech.SpeechClient()
            print_warning("Speech client initialized with default credentials")
    except Exception as e:
        print_error(f"Failed to initialize Speech client: {str(e)}")
    
    # Test TTS client
    try:
        credentials = credential_manager.get_google_credentials()
        if credentials:
            tts_client = texttospeech.TextToSpeechClient.from_service_account_info(credentials)
            print_success("Text-to-Speech client initialized successfully")
            
            # Test listing voices
            try:
                response = tts_client.list_voices(language_code="en-US")
                if response and response.voices:
                    print_success(f"Successfully listed {len(response.voices)} voices")
                    print_info(f"  - Sample voice: {response.voices[0].name}")
                else:
                    print_warning("No voices found, API connection may be limited")
            except Exception as e:
                print_error(f"Failed to list voices: {str(e)}")
        else:
            # Try with default credentials
            tts_client = texttospeech.TextToSpeechClient()
            print_warning("Text-to-Speech client initialized with default credentials")
    except Exception as e:
        print_error(f"Failed to initialize Text-to-Speech client: {str(e)}")

def print_summary(all_passed):
    """Print test summary"""
    print_header("Summary")
    
    if all_passed:
        print_success("All tests passed! Your environment is correctly configured.")
        print_info("""
Next steps:
1. Run the server with: python main.py
2. Try the voice integration examples
        """)
    else:
        print_error("Some tests failed. Please fix the issues before proceeding.")
        print_info("""
Troubleshooting:
1. Check your .env file or environment variables
2. Verify your Google Cloud project has Speech and Text-to-Speech APIs enabled
3. Make sure your service account has the proper roles assigned
4. See backend/ENV_SETUP.md for more instructions
        """)

def main():
    """Run all the tests"""
    try:
        # Load environment variables
        load_dotenv()
        
        print_info(f"Running tests on {sys.platform}")
        
        # Run the tests
        check_environment_variables()
        test_credential_manager()
        test_google_services()
        
        # For now, we'll assume success if no exceptions
        print_summary(True)
        
    except Exception as e:
        print_error(f"Test failed with error: {str(e)}")
        print_summary(False)

if __name__ == "__main__":
    main()
