import os
import sys
import asyncio
from dotenv import load_dotenv

# Add the backend directory to Python path
backend_path = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, backend_path)

from utils.gemini import gemini

async def test_main():
    print("Testing Gemini Service Implementation...")
    
    # Test 1: Code Analysis
    print("\n1. Testing Code Analysis")
    code = """
def sum_numbers(a, b):
    return a + b
    """
    result = await gemini.analyze_code(
        code=code,
        language="python",
        question={
            "title": "Sum Two Numbers",
            "description": "Write a function that returns the sum of two numbers"
        }
    )
    print(f"Analysis Result: {result}\n")
    
    # Test 2: Question Answering
    print("\n2. Testing Question Answering")
    result = await gemini.answer_question(
        "What is time complexity?",
        code_snippet="def bubble_sort(arr): ...",
        language="python"
    )
    print(f"Answer Result: {result}\n")
    
    print("\nAll tests completed!")

if __name__ == "__main__":
    asyncio.run(test_main())
