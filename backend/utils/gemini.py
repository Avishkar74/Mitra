import os
import json
import asyncio
from dotenv import load_dotenv
import google.generativeai as genai
from typing import Dict, Any, List, Optional

# Load environment variables
load_dotenv()

class GeminiService:
    """Service for interacting with Google's Gemini AI"""
    
    def __init__(self):
        """Initialize Gemini API client"""
        self.api_key = os.getenv("GEMINI_API_KEY")
        
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY environment variable is not set")
        
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-pro')
        self.code_model = genai.GenerativeModel('gemini-pro-code')
    
    async def analyze_code(self, code, language, question):
        """Analyze code and provide feedback"""
        prompt = f"""
        You are an expert coding assistant analyzing a solution to the following problem:
        
        Problem: {question['title']}
        
        Description: {question['description']}
        
        The user has submitted the following solution in {language}:
        
        ```{language}
        {code}
        ```
        
        Analyze this code for:
        1. Correctness - Would it solve the problem?
        2. Efficiency - What's the time and space complexity?
        3. Code quality - Is it readable and following best practices?
        4. Suggestions for improvement
        
        Format your response as a JSON with these fields:
        - feedback_type: "syntax", "logic", "efficiency", or "general"
        - message: Your main feedback message
        - emotion: Suggested emotion for AI avatar ("neutral", "positive", "concerned", "surprised", "confused")
        - suggestions: Array of improvement suggestions
        - code_issues: Array of specific issues with optional line numbers
        """
        
        response = await self.model.generate_content_async(prompt)
        return response.text
    
    async def answer_question(self, question, code_snippet=None, language=None):
        """Answer a question about code or programming concepts"""
        prompt = f"""
        You are an expert coding assistant. Answer the following question:
        
        {question}
        """
        
        if code_snippet and language:
            prompt += f"""
            
            Here's the code snippet in {language}:
            
            ```{language}
            {code_snippet}
            ```
            """
        
        prompt += """
        Provide a clear, concise explanation that helps the user understand the concept or solve their problem.
        """
        
        response = await self.model.generate_content_async(prompt)
        return response.text

    async def validate_with_test_cases(self, code: str, language: str, question: Dict[str, Any]) -> Dict[str, Any]:
        """Validate code against test cases"""
        # Get test cases from the question
        test_cases = question.get("test_cases", [])
        if not test_cases:
            return {
                "passed": False,
                "message": "No test cases available for validation",
                "test_results": []
            }
        
        # Prepare the prompt with test cases
        test_cases_str = json.dumps(test_cases)
        
        prompt = f"""
        You are tasked with validating a code solution against test cases. Here's the problem:
        
        Problem: {question['title']}
        
        Description: {question['description']}
        
        The user has submitted the following solution in {language}:
        
        ```{language}
        {code}
        ```
        
        Please validate this code against these test cases:
        {test_cases_str}
        
        For each test case:
        1. Determine if the code would pass the test case
        2. If not, explain why
        
        Return your response as a JSON object with these fields:
        - passed: Boolean indicating if ALL tests passed
        - message: Overall summary message
        - test_results: Array of test results, each containing:
          - test_case_id: ID of the test case
          - passed: Boolean indicating if this test passed
          - input: The input used
          - expected_output: What was expected
          - actual_output: What would be produced (or description if error)
          - message: Explanation of why it passed or failed
        """
        
        # Use the code-specialized model for better code evaluation
        response = await self.code_model.generate_content_async(prompt)
        
        try:
            # Parse the JSON response
            json_response = json.loads(response.text)
            return json_response
        except json.JSONDecodeError:
            # If JSON parsing fails, return a structured error response
            return {
                "passed": False,
                "message": "Error validating code: Could not parse test results",
                "test_results": []
            }

# Singleton instance
gemini = GeminiService()
