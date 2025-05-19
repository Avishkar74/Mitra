import os
import sys
import google.generativeai as genai
from dotenv import load_dotenv

# Add the backend directory to Python path
backend_path = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, backend_path)

def test_gemini_setup():
    print("1. Loading environment variables...")
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("ERROR: GEMINI_API_KEY not found in environment variables")
        return False
    
    print("2. Configuring Gemini...")
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-pro')
        print("3. Testing simple generation...")
        response = model.generate_content("Say hello!")
        print(f"Response: {response.text}")
        return True
    except Exception as e:
        print(f"ERROR: {str(e)}")
        return False

if __name__ == "__main__":
    success = test_gemini_setup()
    print("\nTest result:", "SUCCESS" if success else "FAILED")
