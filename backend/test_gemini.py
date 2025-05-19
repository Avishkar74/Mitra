"""
Test script for Gemini API integration
"""
import asyncio
from utils.gemini import GeminiService

async def test_code_analysis():
    """Test code analysis with Gemini API"""
    
    # Sample JavaScript code
    code = """
    function twoSum(nums, target) {
        // Not an efficient solution
        for (let i = 0; i < nums.length; i++) {
            for (let j = i + 1; j < nums.length; j++) {
                if (nums[i] + nums[j] === target) {
                    return [i, j];
                }
            }
        }
        return [];
    }
    """
    
    # Initialize the service
    service = GeminiService()
    
    # Analyze the code
    result = await service.analyze_code(code, "javascript", 1)
    
    # Print the result
    print("\n=== Code Analysis Results ===")
    print(f"Feedback Type: {result.feedback_type}")
    print(f"Message: {result.message}")
    print(f"Emotion: {result.emotion}")
    
    if result.suggestions:
        print("\nSuggestions:")
        for suggestion in result.suggestions:
            print(f"- {suggestion}")
    
    if result.code_issues:
        print("\nCode Issues:")
        for issue in result.code_issues:
            print(f"Line {issue.line_number}: {issue.message}")
            if issue.suggestion:
                print(f"  Suggestion: {issue.suggestion}")

async def test_question_answering():
    """Test question answering with Gemini API"""
    
    # Sample question
    question = "What's the time complexity of the two sum solution using a hash map?"
    code = """
    function twoSum(nums, target) {
        const map = new Map();
        for (let i = 0; i < nums.length; i++) {
            const complement = target - nums[i];
            if (map.has(complement)) {
                return [map.get(complement), i];
            }
            map.set(nums[i], i);
        }
        return [];
    }
    """
    
    # Initialize the service
    service = GeminiService()
    
    # Get answer
    result = await service.answer_question(
        question=question,
        code_snippet=code,
        language="javascript",
        question_id=1
    )
    
    # Print the result
    print("\n=== Question Answering Results ===")
    print(result)

if __name__ == "__main__":
    # Run tests
    loop = asyncio.get_event_loop()
    loop.run_until_complete(test_code_analysis())
    loop.run_until_complete(test_question_answering())