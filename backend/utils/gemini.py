import google.generativeai as genai
import os
import logging
import json
import asyncio
from typing import List, Dict, Any, Optional, Union
from models.response import AIFeedback, FeedbackType, TestValidationResult, TestResult, CodeIssue
from models.ai import FormattedQuestion
from models.question import CodingQuestion
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logger
logger = logging.getLogger(__name__)

# Get Gemini API key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

class GeminiService:
    """Service for interacting with Google's Gemini API"""
    
    def __init__(self):
        """Initialize the Gemini service"""
        if not GEMINI_API_KEY:
            logger.warning("GEMINI_API_KEY not found in environment variables. Using mock responses.")
            self.use_mock = True
        else:
            self.use_mock = False
            # Configure Gemini API
            genai.configure(api_key=GEMINI_API_KEY)
              # Create model instances
            # Updated model names to match current Google AI model versions
            self.text_model = genai.GenerativeModel('gemini-1.5-pro')
            self.code_model = genai.GenerativeModel('gemini-1.5-pro')
    
    async def analyze_code(
        self, 
        code: str, 
        language: str, 
        question_id: Optional[int] = None
    ) -> AIFeedback:
        """
        Analyze code and provide feedback
        
        Args:
            code: The code to analyze
            language: The programming language
            question_id: Optional ID of the question being solved
            
        Returns:
            AIFeedback object with analysis results
        """
        if self.use_mock:
            return self._mock_analyze_code(code, language)
        
        try:
            # Get the question if ID is provided
            question_context = ""
            if question_id:
                # In a real implementation, we'd fetch the question from the database
                question_context = f"The code is solving question ID {question_id}."
            
            # Craft the prompt
            prompt = f"""
            You are a programming tutor. Analyze the following code in {language} and provide detailed feedback.
            
            {question_context}
            
            The code is:
            ```{language}
            {code}
            ```
            
            Respond with a JSON object containing:
            1. "feedback_type": One of ["positive", "suggestion", "warning", "error"]
            2. "message": A helpful message about the code quality
            3. "emotion": One of ["happy", "neutral", "thinking", "concerned"]
            4. "suggestions": An array of improvement suggestions (optional)
            5. "code_issues": An array of specific issues, each with:
               - "line_number": Line number of the issue
               - "message": Description of the issue
               - "suggestion": Suggested fix (optional)
               
            Only return valid JSON with these fields.
            """
            
            # Call Gemini API
            response = await asyncio.to_thread(
                self.code_model.generate_content,
                prompt
            )
            
            # Parse the response
            try:
                # Try to parse as JSON directly from the text
                response_text = response.text
                feedback_data = json.loads(response_text)
            except json.JSONDecodeError:
                # If that fails, extract JSON from the markdown code block
                import re
                json_match = re.search(r"```json\n(.*?)\n```", response.text, re.DOTALL)
                if json_match:
                    feedback_data = json.loads(json_match.group(1))
                else:
                    raise ValueError("Could not parse JSON response from Gemini")
                
            # Validate and create AIFeedback object
            return AIFeedback(
                feedback_type=feedback_data.get("feedback_type", "neutral"),
                message=feedback_data.get("message", "Code analysis completed."),
                emotion=feedback_data.get("emotion", "neutral"),
                suggestions=feedback_data.get("suggestions"),
                code_issues=[
                    CodeIssue(**issue) 
                    for issue in feedback_data.get("code_issues", [])
                ]
            )
            
        except Exception as e:
            logger.error(f"Error in analyze_code: {str(e)}", exc_info=True)
            # Return a fallback response on error
            return AIFeedback(
                feedback_type=FeedbackType.error,
                message=f"An error occurred during code analysis: {str(e)}",
                emotion="concerned"
            )
    
    async def validate_code(
        self, 
        code: str, 
        language: str, 
        question_id: int
    ) -> TestValidationResult:
        """
        Validate code against test cases
        
        Args:
            code: The code to validate
            language: The programming language
            question_id: ID of the question being solved
            
        Returns:
            TestValidationResult object with test results
        """
        if self.use_mock:
            return self._mock_validate_code(code, language, question_id)
            
        try:
            # In a real implementation, we'd fetch the question and test cases from the database
            # For now, we'll use a simulated question with test cases
            question = {
                "id": question_id,
                "title": "Example Question",
                "test_cases": [
                    {"input": {"nums": [2, 7, 11, 15], "target": 9}, "output": [0, 1]},
                    {"input": {"nums": [3, 2, 4], "target": 6}, "output": [1, 2]},
                    {"input": {"nums": [3, 3], "target": 6}, "output": [0, 1]}
                ]
            }
            
            # Craft the prompt
            prompt = f"""
            You are a code evaluator. Run the following {language} code against the provided test cases.
            
            Code:
            ```{language}
            {code}
            ```
            
            Test Cases:
            {json.dumps(question["test_cases"], indent=2)}
            
            Respond with a JSON object containing:
            1. "passed": Boolean indicating if all tests passed
            2. "message": Overall result message
            3. "test_results": Array of test results, each with:
               - "test_number": Test number (1-based index)
               - "passed": Boolean indicating if this test passed
               - "input": Input values used
               - "expected_output": Expected output
               - "actual_output": Actual output from the code
               - "explanation": Explanation of the result (optional)
               
            Only return valid JSON with these fields.
            """
            
            # Call Gemini API
            response = await asyncio.to_thread(
                self.code_model.generate_content,
                prompt
            )
            
            # Parse the response
            try:
                # Try to parse as JSON directly from the text
                response_text = response.text
                result_data = json.loads(response_text)
            except json.JSONDecodeError:
                # If that fails, extract JSON from the markdown code block
                import re
                json_match = re.search(r"```json\n(.*?)\n```", response.text, re.DOTALL)
                if json_match:
                    result_data = json.loads(json_match.group(1))
                else:
                    raise ValueError("Could not parse JSON response from Gemini")
            
            # Validate and create TestValidationResult
            test_results = [
                TestResult(
                    test_number=result.get("test_number", i+1),
                    passed=result.get("passed", False),
                    input=result.get("input", {}),
                    expected_output=result.get("expected_output"),
                    actual_output=result.get("actual_output"),
                    explanation=result.get("explanation")
                )
                for i, result in enumerate(result_data.get("test_results", []))
            ]
            
            return TestValidationResult(
                passed=result_data.get("passed", False),
                message=result_data.get("message", "Test validation completed"),
                test_results=test_results
            )
            
        except Exception as e:
            logger.error(f"Error in validate_code: {str(e)}", exc_info=True)
            # Return a fallback response on error
            return TestValidationResult(
                passed=False,
                message=f"An error occurred during code validation: {str(e)}",
                test_results=[]
            )
    
    async def answer_question(
        self, 
        question: str, 
        code_snippet: Optional[str] = None,
        language: Optional[str] = None,
        question_id: Optional[int] = None
    ) -> str:
        """
        Answer a user's question about code or programming
        
        Args:
            question: The user's question
            code_snippet: Optional code for context
            language: Optional programming language
            question_id: Optional question ID for context
            
        Returns:
            String response from AI
        """
        if self.use_mock:
            return self._mock_answer_question(question, code_snippet, language)
            
        try:
            # Build context based on available information
            context = []
            if code_snippet:
                code_block = f"```{language or ''}\n{code_snippet}\n```"
                context.append(f"Here's the code I'm referring to:\n{code_block}")
            
            if question_id:
                context.append(f"I'm working on question #{question_id}.")
            
            # Craft the prompt
            prompt = f"""
            You are Mitra, an AI programming tutor who helps people learn coding.
            
            User's question: {question}
            
            {' '.join(context) if context else ''}
            
            Provide a clear, concise, and educational answer to help the user understand.
            Focus on teaching concepts rather than just giving solutions.
            Use code examples where appropriate.
            Be friendly and encouraging.
            """
            
            # Call Gemini API
            response = await asyncio.to_thread(
                self.text_model.generate_content,
                prompt
            )
            
            return response.text.strip()
            
        except Exception as e:
            logger.error(f"Error in answer_question: {str(e)}", exc_info=True)
            return f"I'm sorry, I encountered an error processing your question: {str(e)}"
    
    async def format_question(
        self,
        question_text: str,
        preferred_language: Optional[str] = None
    ) -> FormattedQuestion:
        """
        Format a user-pasted question
        
        Args:
            question_text: The raw question text
            preferred_language: Optional preferred programming language
            
        Returns:
            FormattedQuestion object with structured question
        """
        if self.use_mock:
            return self._mock_format_question(question_text, preferred_language)
            
        try:
            language_hint = f"The preferred programming language is {preferred_language}." if preferred_language else ""
            
            # Craft the prompt
            prompt = f"""
            You are a coding challenge formatter. Format the following raw question text into a structured coding challenge.
            
            Raw question:
            {question_text}
            
            {language_hint}
            
            Respond with a JSON object containing:
            1. "title": A clear title for the question
            2. "description": A detailed description
            3. "examples": Array of examples with "input", "output", and optional "explanation"
            4. "constraints": Array of constraints
            5. "test_cases": Array of test cases with "input" and "output"
            6. "difficulty_estimate": One of ["easy", "medium", "hard"]
            
            Only return valid JSON with these fields.
            """
            
            # Call Gemini API
            response = await asyncio.to_thread(
                self.code_model.generate_content,
                prompt
            )
            
            # Parse the response
            try:
                # Try to parse as JSON directly from the text
                response_text = response.text
                formatted_data = json.loads(response_text)
            except json.JSONDecodeError:
                # If that fails, extract JSON from the markdown code block
                import re
                json_match = re.search(r"```json\n(.*?)\n```", response.text, re.DOTALL)
                if json_match:
                    formatted_data = json.loads(json_match.group(1))
                else:
                    raise ValueError("Could not parse JSON response from Gemini")
            
            # Validate and create FormattedQuestion
            return FormattedQuestion(
                title=formatted_data.get("title", "Untitled Question"),
                description=formatted_data.get("description", question_text),
                examples=formatted_data.get("examples", []),
                constraints=formatted_data.get("constraints", []),
                test_cases=formatted_data.get("test_cases", []),
                difficulty_estimate=formatted_data.get("difficulty_estimate", "medium")
            )
            
        except Exception as e:
            logger.error(f"Error in format_question: {str(e)}", exc_info=True)
            # Return a basic formatted question on error
            return FormattedQuestion(
                title="Untitled Question",
                description=question_text,
                examples=[],
                constraints=[],
                test_cases=[],
                difficulty_estimate="medium"            )
            
    async def correct_stt_output(
        self,
        transcript: str,
        original_confidence: float,
        programming_context: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Process speech-to-text output to correct technical programming terms
        and improve recognition of programming explanations
        
        Args:
            transcript: The raw transcript from speech recognition
            original_confidence: The confidence score from the speech recognition
            programming_context: Optional context to guide the correction
            
        Returns:
            Dictionary with corrected transcript and confidence score
        """
        try:
            if self.use_mock:
                # Just return the original in mock mode
                return {
                    "transcript": transcript,
                    "confidence": original_confidence,
                    "was_corrected": False
                }
                
            # Skip correction for very short transcripts or high confidence ones
            if len(transcript.strip()) < 10 or original_confidence > 0.95:
                return {
                    "transcript": transcript,
                    "confidence": original_confidence,
                    "was_corrected": False
                }
            
            # Pre-process common spoken forms of code syntax
            # This can catch obvious cases before using AI
            common_replacements = {
                r'\bi equals zero\b': 'i = 0',
                r'\bj equals zero\b': 'j = 0',
                r'\bi equals one\b': 'i = 1',
                r'\bi equal zero\b': 'i = 0',
                r'\bfor i in range\b': 'for i in range',
                r'\bif i is less than\b': 'if i < ',
                r'\bif i less than\b': 'if i < ',
                r'\bi plus plus\b': 'i++',
                r'\bi minus minus\b': 'i--',
                r'\bi plus equal\b': 'i += ',
                r'\bi plus equals\b': 'i += ',
                r'\bless than or equal\b': '<=',
                r'\bgreater than or equal\b': '>=',
                r'\bequal equal\b': '==',
                r'\bequals equals\b': '==',
                r'\btriple equal\b': '===',
                r'\bnot equal\b': '!=',
                r'\bnull\b': 'null',
                r'\bundefined\b': 'undefined',
                r'\bTrue\b': 'True',
                r'\bFalse\b': 'False',
                r'\bNone\b': 'None',
                r'\bbig-O of n\b': 'O(n)',
                r'\bbig O of n\b': 'O(n)',
                r'\bbig O of n squared\b': 'O(n²)',
                r'\bbig O of one\b': 'O(1)',
                r'\bO of log n\b': 'O(log n)'
            }
            
            # Apply simple replacements
            processed_transcript = transcript
            import re
            for pattern, replacement in common_replacements.items():
                processed_transcript = re.sub(pattern, replacement, processed_transcript, flags=re.IGNORECASE)
            
            # Prepare context information for AI correction
            context_info = ""
            if programming_context:
                if programming_context.get("language"):
                    context_info += f"Programming language: {programming_context['language']}\n"
                if programming_context.get("framework"):
                    context_info += f"Framework: {programming_context['framework']}\n"
                if programming_context.get("technical_terms"):
                    terms = ", ".join(programming_context['technical_terms'])
                    context_info += f"Technical terms that may appear: {terms}\n"
            
            # Add the context to the prompt if available
            context_section = f"\nContext information:\n{context_info}" if context_info else ""
                        
            # Construct the prompt for Gemini AI
            prompt = f"""
            You are an expert programming assistant helping with speech-to-text correction.
            Below is the raw transcript of a programming explanation that may contain
            misrecognized technical terms or syntax.{context_section}
            
            Please correct any misrecognized programming terms, variable names, syntax, and logical expressions.
            Return ONLY the corrected text with no explanation or additional content.

            For example:
            - Change "i equals zero" to "i = 0"
            - Change "for loop eye from zero to n" to "for loop i from 0 to n"
            - Change "if eks is less than why" to "if x < y"
            - Fix technical terms like "big oh of n" to "O(n)"
            - Convert spoken code syntax to proper code: "for i in range of 10" to "for i in range(10)"
            - Add proper punctuation and formatting for code blocks
            - Fix variable names that might be misheard: "deck" could be "deque", "stack", etc.
            - Recognize common algorithm names and data structures
            
            Raw transcript: {processed_transcript}
            """
            
            # Generate the corrected text
            logger.info(f"Requesting AI correction for STT transcript: '{transcript[:50]}...'")
            generation = await asyncio.to_thread(
                self.code_model.generate_content,
                prompt
            )
            
            corrected_text = generation.text.strip()
            logger.info(f"AI corrected transcript: '{corrected_text[:50]}...'")
            
            # If the AI didn't return anything usable, fall back to the original
            if not corrected_text or len(corrected_text) < 5:
                return {
                    "transcript": transcript,
                    "confidence": original_confidence,
                    "was_corrected": False
                }
                
            # Boost confidence slightly for the corrected transcript
            # since we've applied AI processing
            adjusted_confidence = min(0.99, original_confidence + 0.05)
            
            return {
                "transcript": corrected_text,
                "confidence": adjusted_confidence,
                "was_corrected": True,
                "original_transcript": transcript,
                "original_confidence": original_confidence
            }
            
        except Exception as e:
            logger.error(f"Error in AI correction of STT: {str(e)}", exc_info=True)
            # Fall back to original transcript on error
            return {
                "transcript": transcript,
                "confidence": original_confidence,
                "was_corrected": False,
                "error": str(e)
            }
    
    # Mock methods for development/testing without API key
    def _mock_analyze_code(self, code: str, language: str) -> AIFeedback:
        """Mock code analysis response"""
        code_length = len(code)
        
        # Simple logic to generate different responses based on code content
        if code_length < 10:
            return AIFeedback(
                feedback_type=FeedbackType.warning,
                message="Your code seems too short to be a complete solution.",
                emotion="concerned",
                suggestions=["Make sure you've implemented the full solution."]
            )
        elif "print" in code and language in ["python", "javascript"]:
            return AIFeedback(
                feedback_type=FeedbackType.suggestion,
                message="Your code looks good, but consider removing debug print statements.",
                emotion="neutral",
                suggestions=["Remove debug print statements for production code."],
                code_issues=[
                    CodeIssue(
                        line_number=code.split("\n").index(next(line for line in code.split("\n") if "print" in line)) + 1,
                        message="Debug print statement",
                        suggestion="Remove or comment out this print statement for production code."
                    )
                ]
            )
        else:
            return AIFeedback(
                feedback_type=FeedbackType.positive,
                message="Your code looks good! It's well-structured and readable.",
                emotion="happy"
            )
    
    def _mock_validate_code(self, code: str, language: str, question_id: int) -> TestValidationResult:
        """Mock code validation response"""
        # Simple logic to generate pass/fail based on code content and question ID
        all_passed = len(code) > 50 and "return" in code
        
        test_results = [
            TestResult(
                test_number=1,
                passed=all_passed,
                input={"nums": [2, 7, 11, 15], "target": 9},
                expected_output=[0, 1],
                actual_output=[0, 1] if all_passed else None,
                explanation="The solution correctly returns indices of the two numbers that sum to target."
            ),
            TestResult(
                test_number=2,
                passed=all_passed,
                input={"nums": [3, 2, 4], "target": 6},
                expected_output=[1, 2],
                actual_output=[1, 2] if all_passed else None,
                explanation="The solution handles arrays with more than two elements."
            )
        ]
        
        message = "All tests passed! Your solution is correct." if all_passed else "Some tests failed. Review your solution."
        
        return TestValidationResult(
            passed=all_passed,
            message=message,
            test_results=test_results
        )
    
    def _mock_answer_question(self, question: str, code_snippet: Optional[str], language: Optional[str]) -> str:
        """Mock question answering response"""
        # Simple logic to generate different responses based on question content
        if "how" in question.lower():
            return "To solve this problem, you can use a hash map to store values as you iterate through the array. This gives you O(n) time complexity instead of the naive O(n²) approach with nested loops."
        elif "why" in question.lower():
            return "This approach is better because it reduces the time complexity from O(n²) to O(n), making it much more efficient for large inputs. The space complexity is O(n) in the worst case, which is a good trade-off."
        else:
            return "I'm happy to help with your coding journey! Please let me know if you have specific questions about the problem, algorithm design, or programming concepts."
    
    def _mock_format_question(self, question_text: str, preferred_language: Optional[str]) -> FormattedQuestion:
        """Mock question formatting response"""
        language = preferred_language or "python"
        
        # Generate a simple formatted question 
        return FormattedQuestion(
            title="Two Sum",
            description="Given an array of integers nums and an integer target, return indices of the two numbers such that they add up to target.",
            examples=[
                {
                    "input": "nums = [2,7,11,15], target = 9",
                    "output": "[0,1]",
                    "explanation": "Because nums[0] + nums[1] == 9, we return [0, 1]."
                }
            ],
            constraints=[
                "2 <= nums.length <= 104",
                "-109 <= nums[i] <= 109",
                "-109 <= target <= 109",
                "Only one valid answer exists."
            ],
            test_cases=[
                {"input": {"nums": [2, 7, 11, 15], "target": 9}, "output": [0, 1]},
                {"input": {"nums": [3, 2, 4], "target": 6}, "output": [1, 2]}
            ],
            difficulty_estimate="easy"
        )