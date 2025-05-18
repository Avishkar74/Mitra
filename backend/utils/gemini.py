import os
from dotenv import load_dotenv
import google.generativeai as genai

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

# Singleton instance
gemini = GeminiService()
