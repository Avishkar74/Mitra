import asyncio
from utils.gemini import gemini

async def test_gemini():
    try:
        # Test basic question answering
        result = await gemini.answer_question("What is Python?")
        print("Question answering test:")
        print(result)
        print("\n---\n")

        # Test code analysis
        code = """
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)
"""
        result = await gemini.analyze_code(
            code=code,
            language="python",
            question={
                "title": "Fibonacci Sequence",
                "description": "Write a function to calculate the nth Fibonacci number"
            }
        )
        print("Code analysis test:")
        print(result)

    except Exception as e:
        print(f"Error testing Gemini integration: {str(e)}")

if __name__ == "__main__":
    asyncio.run(test_gemini())
