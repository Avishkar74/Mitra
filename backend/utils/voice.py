import os
import logging
import json
from typing import Optional, Dict, Any, Union, List
import base64
from google.cloud import speech, texttospeech
from dotenv import load_dotenv
from utils.credentials import credential_manager

# Load environment variables
load_dotenv()

# Configure logger
logger = logging.getLogger(__name__)

# Path to store user-specific technical term preferences
USER_TERMS_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "user_technical_terms.json")

class VoiceService:
    """Service for speech-to-text and text-to-speech conversions"""
    
    def __init__(self):
        """Initialize Google Cloud clients"""
        # Get credentials from credential manager
        credentials = credential_manager.get_google_credentials()
        
        # Initialize clients with credentials if available
        if credentials:
            self.speech_client = speech.SpeechClient.from_service_account_info(credentials)
            self.tts_client = texttospeech.TextToSpeechClient.from_service_account_info(credentials)
            logger.info("Voice service initialized with credentials")
        else:
            # Fall back to default credentials (environment variable or key file)
            self.speech_client = speech.SpeechClient()
            self.tts_client = texttospeech.TextToSpeechClient()
            logger.info("Voice service initialized with default credentials")
        
        # Load any user-specific technical terms
        self.user_technical_terms = self.load_user_technical_terms()
        
    def load_user_technical_terms(self) -> Dict[str, List[str]]:
        """Load user-specific technical terms from storage"""
        try:
            if os.path.exists(USER_TERMS_PATH):
                with open(USER_TERMS_PATH, 'r') as f:
                    return json.load(f)
            else:
                # Create default structure
                terms = {
                    "global": [],  # Terms applicable to all users
                    "user_specific": {}  # User-specific terms
                }
                # Ensure the directory exists
                os.makedirs(os.path.dirname(USER_TERMS_PATH), exist_ok=True)
                # Save the default structure
                with open(USER_TERMS_PATH, 'w') as f:
                    json.dump(terms, f, indent=2)
                return terms
        except Exception as e:
            logger.error(f"Error loading user technical terms: {str(e)}")
            return {"global": [], "user_specific": {}}
    
    async def add_user_technical_term(self, user_id: str, term: str) -> bool:
        """
        Add a user-specific technical term to improve future recognition
        
        Args:
            user_id: User ID to associate the term with
            term: Technical term to add
            
        Returns:
            Success status
        """
        try:
            # Add to user-specific terms
            if user_id not in self.user_technical_terms["user_specific"]:
                self.user_technical_terms["user_specific"][user_id] = []
                
            # Don't add duplicates
            if term not in self.user_technical_terms["user_specific"][user_id]:
                self.user_technical_terms["user_specific"][user_id].append(term)
                
                # Save the updated terms
                with open(USER_TERMS_PATH, 'w') as f:
                    json.dump(self.user_technical_terms, f, indent=2)
                    
                logger.info(f"Added user-specific technical term '{term}' for user {user_id}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error adding user technical term: {str(e)}")
            return False
            
    async def add_global_technical_term(self, term: str) -> bool:
        """
        Add a global technical term to improve recognition for all users
        
        Args:
            term: Technical term to add
            
        Returns:
            Success status
        """
        try:
            # Don't add duplicates
            if term not in self.user_technical_terms["global"]:
                self.user_technical_terms["global"].append(term)
                
                # Save the updated terms
                with open(USER_TERMS_PATH, 'w') as f:
                    json.dump(self.user_technical_terms, f, indent=2)
                    
                logger.info(f"Added global technical term '{term}'")
                return True
            return False
        except Exception as e:
            logger.error(f"Error adding global technical term: {str(e)}")
            return False
            
    async def speech_to_text(self, audio_content: bytes, language_code: str = "en-US", user_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Convert speech audio to text
        
        Args:
            audio_content: Audio bytes
            language_code: Language code (default: en-US)
            user_id: Optional user ID to incorporate user-specific technical terms
            
        Returns:
            Dictionary with transcription result
        """
        try:            # Log audio size for debugging
            logger.info(f"Processing audio of size: {len(audio_content)} bytes")
            
            # Create speech recognition config with enhanced settings for programming discussions
            # Prepare speech contexts - include any user-specific or global terms
            speech_contexts = [
                speech.SpeechContext(
                    phrases=[
                        # Programming keywords that might be misheard
                        "for loop", "while loop", "if statement", "function", "variable", 
                        "algorithm", "complexity", "time complexity", "space complexity",
                        "equals", "increment", "decrement", "iteration", "array", "list", 
                        "dictionary", "hash map", "big O notation", "O(n)", "O(1)", "O(n²)",
                        "i++", "i--", "i += 1", "i = i + 1", "less than", "greater than",
                        "equals to", "not equal to", "equal to", "null", "undefined",
                        "python", "javascript", "java", "typescript", "code", "coding"
                    ],
                    boost=10.0  # Give high boost to these phrases
                ),
                speech.SpeechContext(
                    phrases=[
                        # Additional programming syntax that often gets misrecognized
                        "curly braces", "parentheses", "square brackets", "semicolon",
                        "colon", "dot notation", "arrow function", "lambda function",
                        "ternary operator", "logical operator", "bitwise operator",
                        "assignment operator", "comparison operator", "boolean expression",
                        "string concatenation", "template literal", "regex", "regular expression",
                        "class method", "constructor", "inheritance", "polymorphism",
                        "encapsulation", "abstraction", "interface", "implementation",
                        "exception handling", "try catch", "try except", "finally block", 
                        "async await", "promise", "callback", "higher order function",
                        "map", "filter", "reduce", "forEach", "for of", "for in",
                        "binary search", "depth first search", "breadth first search",
                        "dynamic programming", "greedy algorithm", "recursion",
                        "memoization", "backtracking", "quicksort", "merge sort"
                    ],
                    boost=8.0
                ),
                speech.SpeechContext(
                    phrases=[
                        # Common programming variables and operators
                        "i equals 0", "j equals 0", "k equals 0", "n equals", "m equals",
                        "x equals", "y equals", "z equals", "a equals", "b equals",
                        "i less than n", "j less than m", "i less than length", 
                        "i less than or equal to", "i greater than or equal to",
                        "i plus plus", "j minus minus", "plus equals", "minus equals",
                        "times equals", "divide equals", "modulo equals", "i plus j",
                        "result equals", "sum equals", "count equals", "index equals",
                        "key equals", "value equals", "return result", "return true",
                        "return false", "return null", "return undefined", "break", "continue"
                    ],
                    boost=9.0
                )
            ]
            
            # Add global technical terms if available
            if self.user_technical_terms.get("global"):
                global_terms = self.user_technical_terms["global"]
                speech_contexts.append(speech.SpeechContext(
                    phrases=global_terms,
                    boost=11.0  # Give even higher boost to custom terms
                ))
                
            # Add user-specific technical terms if user_id is provided
            if user_id and user_id in self.user_technical_terms.get("user_specific", {}):
                user_terms = self.user_technical_terms["user_specific"][user_id]
                speech_contexts.append(speech.SpeechContext(
                    phrases=user_terms,
                    boost=12.0  # Give highest boost to user-specific terms
                ))                # No need for duplicate speech contexts, they've already been defined above
                config = speech.RecognitionConfig(
                    encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
                    sample_rate_hertz=16000,                    language_code=language_code,
                    model="latest_long",  # Use the long-form model for better technical context
                    use_enhanced=True,  # Use enhanced model for better accuracy
                    audio_channel_count=1,  # Mono audio
                    enable_word_time_offsets=True,  # Enable word timings to help with segmentation
                    profanity_filter=False,  # No need for profanity filtering in coding context
                    max_alternatives=5,  # Increased alternatives for better accuracy
                    enable_spoken_punctuation=True,  # Help with technical terms that include punctuation
                    enable_automatic_punctuation=True,  # Enable automatic punctuation
                    speech_contexts=speech_contexts
                )
            
            # Create audio object
            audio = speech.RecognitionAudio(content=audio_content)
            
            # Perform speech recognition
            response = self.speech_client.recognize(config=config, audio=audio)
              # Log the response for debugging
            logger.info(f"Speech-to-Text response received with {len(response.results)} results")
            
            # Process the response - concatenate results into a single transcript where possible
            results = []
            full_transcript = ""
            total_confidence = 0.0
            count = 0
            
            # First collect all alternatives with detailed information for better combining
            all_alternatives = []
            all_segments = []
            
            # Dictionary to track potential programming terms for prioritization
            programming_terms = {
                "for loop": 0, "while loop": 0, "if statement": 0, "function": 0, 
                "variable": 0, "array": 0, "list": 0, "dictionary": 0, "hash map": 0,
                "complexity": 0, "algorithm": 0, "equals": 0, "increment": 0, "i plus plus": 0,
                "less than": 0, "greater than": 0, "equal to": 0, "not equal": 0,
                "class": 0, "method": 0, "object": 0, "inheritance": 0, "iteration": 0,
                "big o": 0, "o of n": 0, "o of n squared": 0, "o of one": 0, "o of log n": 0
            }
            
            # First, collect all results and identify potential programming terms
            for i, result in enumerate(response.results):
                for j, alternative in enumerate(result.alternatives):
                    # Extract transcript text
                    transcript = alternative.transcript.strip()
                    confidence = alternative.confidence
                    
                    # Check for programming terms to boost
                    for term in programming_terms:
                        if term.lower() in transcript.lower():
                            programming_terms[term] += 1
                    
                    # Store all alternatives with position info for better combining
                    all_alternatives.append({
                        "transcript": transcript,
                        "confidence": confidence,
                        "segment": i,
                        "alternative_rank": j
                    })
                    
                    # Only store the best alternative for each segment
                    if j == 0:  # First alternative has highest confidence
                        all_segments.append({
                            "transcript": transcript,
                            "confidence": confidence,
                            "segment_index": i
                        })
            
            # Now combine transcripts with a smarter approach for handling technical content
            
            # If we have multiple segments, use a weighted combination approach
            if len(all_segments) > 0:
                # First try to identify if this is a technical explanation by scoring programming terms
                programming_term_count = sum(programming_terms.values())
                is_technical_content = programming_term_count > 1
                
                # For technical content, use stricter confidence thresholds
                confidence_threshold = 0.5 if not is_technical_content else 0.4
                
                # Filter segments by confidence, relaxing threshold for technical content
                good_segments = [seg for seg in all_segments if seg["confidence"] > confidence_threshold]
                
                if good_segments:
                    # Sort segments by their position to maintain correct order
                    good_segments.sort(key=lambda x: x["segment_index"])
                    
                    # Join segments with appropriate spacing
                    segments_text = []
                    for i, segment in enumerate(good_segments):
                        text = segment["transcript"]
                        
                        # Check if this segment should be connected to the previous one
                        if i > 0:
                            prev_text = good_segments[i-1]["transcript"]
                            
                            # Don't add space if the previous segment ends with an incomplete word
                            # or if this segment starts with punctuation
                            if (prev_text.endswith('-') or 
                                (text and text[0] in '.,;:!?') or
                                prev_text.endswith(' ')):
                                segments_text.append(text)
                            else:
                                segments_text.append(' ' + text)
                        else:
                            segments_text.append(text)
                    
                    full_transcript = ''.join(segments_text)
                    
                    # Calculate weighted confidence based on segment length
                    total_length = sum(len(seg["transcript"]) for seg in good_segments)
                    weighted_confidence = sum(
                        seg["confidence"] * len(seg["transcript"]) / total_length 
                        for seg in good_segments
                    ) if total_length > 0 else 0
                    
                    # Boost confidence if programming terms were detected consistently
                    if is_technical_content:
                        # Gently boost confidence for technical content to compensate for complexity
                        programming_term_boost = min(0.05, 0.01 * programming_term_count)
                        weighted_confidence = min(0.99, weighted_confidence + programming_term_boost)
                    
                    # Add the combined result first with metadata
                    results.append({
                        "transcript": full_transcript,
                        "confidence": weighted_confidence,
                        "is_combined": True,
                        "segments_count": len(good_segments),
                        "is_technical_content": is_technical_content
                    })
                
                # Include all individual alternatives with their detailed info
                for alt in all_alternatives:
                    # Remove the position tracking fields before returning
                    clean_alt = {
                        "transcript": alt["transcript"],
                        "confidence": alt["confidence"]
                    }
                    results.append(clean_alt)
            
            # If no results were found, add diagnostic information
            if not results:
                logger.warning("No transcription results returned - no speech detected")
            
            return {
                "success": True,
                "results": results or [{"transcript": "No speech detected", "confidence": 0.0}]
            }
        except Exception as e:
            logger.error(f"Error in speech-to-text conversion: {str(e)}", exc_info=True)
            return {
                "success": False,
                "error": str(e)
            }
    
    async def text_to_speech(self, text: str, language_code: str = "en-US", 
                            voice_name: str = "en-US-Standard-C", 
                            speaking_rate: float = 1.0) -> Dict[str, Any]:
        """
        Convert text to speech audio
        
        Args:
            text: Text to convert to speech
            language_code: Language code (default: en-US)
            voice_name: Voice name (default: en-US-Standard-C)
            speaking_rate: Speaking rate (default: 1.0)
            
        Returns:
            Dictionary with audio content in base64 encoding
        """
        try:
            # Set the text input to be synthesized
            synthesis_input = texttospeech.SynthesisInput(text=text)
            
            # Build the voice request
            voice = texttospeech.VoiceSelectionParams(
                language_code=language_code,
                name=voice_name
            )
            
            # Select the type of audio file to return
            audio_config = texttospeech.AudioConfig(
                audio_encoding=texttospeech.AudioEncoding.MP3,
                speaking_rate=speaking_rate
            )
            
            # Perform the text-to-speech request
            response = self.tts_client.synthesize_speech(
                input=synthesis_input,
                voice=voice,
                audio_config=audio_config
            )
            
            # Encode the audio content as base64
            audio_base64 = base64.b64encode(response.audio_content).decode('utf-8')
            
            return {
                "success": True,
                "audio_content": audio_base64,
                "audio_format": "mp3"
            }
        except Exception as e:
            logger.error(f"Error in text-to-speech conversion: {str(e)}", exc_info=True)
            return {
                "success": False,
                "error": str(e)
            }

    async def get_available_voices(self, language_code: Optional[str] = None) -> Dict[str, Any]:
        """
        Get available voices for text-to-speech
        
        Args:
            language_code: Optional language code to filter voices
            
        Returns:
            Dictionary with list of available voices
        """
        try:
            # List available voices
            response = self.tts_client.list_voices(language_code=language_code)
            
            voices = []
            for voice in response.voices:
                voice_data = {
                    "name": voice.name,
                    "gender": texttospeech.SsmlVoiceGender(voice.ssml_gender).name,
                    "language_codes": list(voice.language_codes),
                    "natural_sample_rate_hertz": voice.natural_sample_rate_hertz
                }
                voices.append(voice_data)
            
            return {
                "success": True,
                "voices": voices
            }
        except Exception as e:
            logger.error(f"Error fetching available voices: {str(e)}", exc_info=True)
            return {
                "success": False,
                "error": str(e)
            }

    async def learn_from_correction(
        self,
        original_text: str,
        corrected_text: str,
        user_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Learn from AI corrections to improve future speech recognition
        by analyzing differences between original and corrected text
        
        Args:
            original_text: The original transcript from speech recognition
            corrected_text: The AI-corrected version
            user_id: Optional user ID to store personalized terms
            
        Returns:
            Dictionary with learned terms
        """
        try:
            # Don't process if texts are identical
            if original_text == corrected_text:
                return {"success": True, "learned": False, "reason": "texts_identical"}
                
            # Look for programming constructs in the corrected text that weren't in the original
            potential_terms = []
            
            # Check for common code patterns in corrected text
            code_patterns = [
                (r'for\s*\(.*\)', "for loop construct"),
                (r'while\s*\(.*\)', "while loop construct"),
                (r'if\s*\(.*\)', "if statement"),
                (r'else\s*\{', "else statement"),
                (r'function\s+\w+\s*\(', "function declaration"),
                (r'class\s+\w+', "class declaration"),
                (r'[a-zA-Z_][a-zA-Z0-9_]*\s*=\s*[0-9]+', "variable assignment"),
                (r'[a-zA-Z_][a-zA-Z0-9_]*\+\+', "increment"),
                (r'[a-zA-Z_][a-zA-Z0-9_]*--', "decrement"),
                (r'[a-zA-Z_][a-zA-Z0-9_]*\s*\+=', "add assignment"),
                (r'[a-zA-Z_][a-zA-Z0-9_]*\s*-=', "subtract assignment"),
                (r'[a-zA-Z_][a-zA-Z0-9_]*\s*\*=', "multiply assignment"),
                (r'[a-zA-Z_][a-zA-Z0-9_]*\s*/=', "divide assignment")
            ]
            
            # Process corrected text to find patterns that suggest technical terms
            import re
            for pattern, term_type in code_patterns:
                matches = re.findall(pattern, corrected_text)
                for match in matches:
                    if len(match) > 3 and len(match) < 40:  # Reasonable term length
                        # Check if this pattern exists in original text
                        if match not in original_text:
                            potential_terms.append(match)
            
            # Learn only a limited number of terms per correction
            terms_to_learn = potential_terms[:5]  # Limit to prevent over-learning
            
            # Store the learned terms
            learned_terms = []
            for term in terms_to_learn:
                if user_id:
                    # Add as user-specific term
                    if await self.add_user_technical_term(user_id, term):
                        learned_terms.append(term)
                else:
                    # Add as global term
                    if await self.add_global_technical_term(term):
                        learned_terms.append(term)
            
            return {
                "success": True,
                "learned": len(learned_terms) > 0,
                "terms": learned_terms
            }
        except Exception as e:
            logger.error(f"Error learning from correction: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

# Create a singleton instance
voice_service = VoiceService()
