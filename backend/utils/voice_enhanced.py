import os
import logging
import json
import re
import time
from typing import Optional, Dict, Any, Union, List, Tuple
import base64
from google.cloud import speech, texttospeech
from google.cloud.speech_v1.types import RecognitionConfig
from dotenv import load_dotenv
from utils.credentials import credential_manager
from models.voice_enhanced import (
    SpeechDiarizationSettings,
    CodeBlockRecognitionSettings,
    EnhancedSpeechToTextRequest,
    EnhancedSpeechToTextResponse,
    EnhancedTranscriptionResult,
    CodeBlock,
    SpeakerSegment,
    FeedbackEvent,
    RealTimeFeedbackResponse
)

# Load environment variables
load_dotenv()

# Configure logger
logger = logging.getLogger(__name__)

class EnhancedVoiceService:
    """Enhanced voice service with support for code recognition and speaker diarization"""
    
    def __init__(self):
        """Initialize the enhanced voice service with Google Cloud credentials"""
        credentials = credential_manager.get_google_credentials()
        
        if credentials:
            self.speech_client = speech.SpeechClient.from_service_account_info(credentials)
            self.tts_client = texttospeech.TextToSpeechClient.from_service_account_info(credentials)
            logger.info("Enhanced voice service initialized with credentials")
        else:
            self.speech_client = speech.SpeechClient()
            self.tts_client = texttospeech.TextToSpeechClient()
            logger.info("Enhanced voice service initialized with default credentials")
            
        # Initialize code block recognition patterns
        self.code_patterns = {
            "python": [
                (r'def\s+\w+\s*\(.*\):', "function definition"),
                (r'class\s+\w+.*:', "class definition"),
                (r'if\s+.*:', "if statement"),
                (r'elif\s+.*:', "else if statement"),
                (r'else\s*:', "else statement"),
                (r'for\s+\w+\s+in\s+.*:', "for loop"),
                (r'while\s+.*:', "while loop"),
                (r'try\s*:', "try block"),
                (r'except.*:', "except block"),
                (r'import\s+\w+', "import statement"),
                (r'from\s+\w+\s+import', "import statement"),
                (r'\w+\s*=\s*\w+', "assignment"),
                (r'return\s+.*', "return statement"),
                (r'print\s*\(.*\)', "print statement"),
                (r'lambda\s+.*:', "lambda function")
            ],
            "javascript": [
                (r'function\s+\w+\s*\(.*\)\s*\{', "function definition"),
                (r'const\s+\w+\s*=\s*', "constant declaration"),
                (r'let\s+\w+\s*=\s*', "variable declaration"),
                (r'var\s+\w+\s*=\s*', "variable declaration"),
                (r'if\s*\(.*\)\s*\{', "if statement"),
                (r'else\s+if\s*\(.*\)\s*\{', "else if statement"),
                (r'else\s*\{', "else statement"),
                (r'for\s*\(.*\)\s*\{', "for loop"),
                (r'while\s*\(.*\)\s*\{', "while loop"),
                (r'switch\s*\(.*\)\s*\{', "switch statement"),
                (r'case\s+.*:', "case statement"),
                (r'try\s*\{', "try block"),
                (r'catch\s*\(.*\)\s*\{', "catch block"),
                (r'class\s+\w+\s*(\s+extends\s+\w+)?\s*\{', "class definition"),
                (r'=>', "arrow function"),
                (r'return\s+.*', "return statement"),
                (r'import\s+.*from', "import statement"),
                (r'export\s+', "export statement"),
                (r'console\.log\s*\(.*\)', "console log")
            ],
            "general": [
                (r'\{\s*\n', "code block start"),
                (r'\n\s*\}', "code block end"),
                (r'[\w\.]+\((\'.*\'|\".*\"|[^\)]*)?\)', "function call"),
                (r'[\w\.]+\[.*\]', "array/index access"),
                (r'\b(true|false|null|undefined|None|True|False)\b', "literal"),
                (r'\/\/.*', "comment"),
                (r'#.*', "comment"),
                (r'\/\*.*\*\/', "block comment"),
                (r'\".*\"', "string"),
                (r'\'.*\'', "string")
            ]
        }
        
        # Cache for session continuation
        self.session_cache = {}
        
        # Dictionary to store user technical terms
        self.user_technical_terms = {
            "global": [],
            "user_specific": {}
        }
        
    async def speech_to_text(
        self, 
        request: EnhancedSpeechToTextRequest
    ) -> EnhancedSpeechToTextResponse:
        """
        Unified speech-to-text processing with advanced features for code recognition and speaker diarization.
        
        Args:
            request: Enhanced speech-to-text request with parameters for advanced features
            
        Returns:
            Enhanced transcription with code blocks and speaker segments
        """
        try:
            start_time = time.time()
            
            # Decode the audio content if it's a base64 string
            if isinstance(request.audio_content, str):
                audio_content = base64.b64decode(request.audio_content)
            else:
                audio_content = request.audio_content
            
            # Configure recognition options
            config_kwargs = {
                "encoding": speech.RecognitionConfig.AudioEncoding.LINEAR16,
                "sample_rate_hertz": 16000,
                "language_code": request.language_code,
                "enable_automatic_punctuation": True,
                "model": "latest_long",
                "use_enhanced": True,
                "audio_channel_count": 1,
                "enable_word_time_offsets": True,
                "profanity_filter": False,
                "max_alternatives": 3
            }
            
            # Create speech contexts based on recognition mode
            speech_contexts = await self._create_speech_contexts(
                mode=request.recognition_mode, 
                user_id=request.user_id,
                additional_phrases=request.context_phrases
            )
            
            # Add speech contexts to config
            config_kwargs["speech_contexts"] = speech_contexts
            
            # Enable speaker diarization if requested
            if request.diarization and request.diarization.enable:
                logger.info("Enabling speaker diarization")
                config_kwargs["diarization_config"] = speech.SpeakerDiarizationConfig(
                    enable_speaker_diarization=True,
                    min_speaker_count=request.diarization.min_speaker_count,
                    max_speaker_count=request.diarization.max_speaker_count
                )
            
            # Create the recognition config
            config = speech.RecognitionConfig(**config_kwargs)
            
            # Create audio object
            audio = speech.RecognitionAudio(content=audio_content)
            
            # Check if we have a session ID and should continue from previous recognition
            if request.session_id and request.session_id in self.session_cache:
                logger.info(f"Continuing recognition session {request.session_id}")
                # For continued sessions, we might want to adjust context based on previous transcripts
            
            # Choose between synchronous and long-running recognition based on audio length
            # For longer audio (> 60 seconds), use long_running_recognize
            audio_length = len(audio_content) / (16000 * 2)  # Approximate length in seconds (16kHz, 2 bytes per sample)
            
            if audio_length > 60 or request.enable_real_time_feedback:
                logger.info(f"Using long-running recognition for audio of length ~{audio_length:.2f}s")
                operation = self.speech_client.long_running_recognize(config=config, audio=audio)
                
                # Send progress events if real-time feedback is requested
                if request.enable_real_time_feedback:
                    await self._send_progress_events(operation)
                    
                response = operation.result()
            else:
                # For shorter audio, use synchronous recognition
                logger.info(f"Using synchronous recognition for audio of length ~{audio_length:.2f}s")
                response = self.speech_client.recognize(config=config, audio=audio)
            
            # Process the response into enhanced format
            results = await self._process_recognition_results(
                response=response,
                recognize_code_blocks=request.code_block_recognition.enable if request.code_block_recognition else False,
                code_formatting=request.code_block_recognition.format_code if request.code_block_recognition else False,
                programming_languages=request.code_block_recognition.programming_languages if request.code_block_recognition else ["python", "javascript"],
                has_diarization=request.diarization.enable if request.diarization else False
            )
            
            # Cache session information if needed
            if request.session_id:
                self.session_cache[request.session_id] = {
                    "last_transcript": results[0].transcript if results else "",
                    "timestamp": time.time(),
                    "recognition_mode": request.recognition_mode
                }
            
            # Calculate processing time
            processing_time_ms = int((time.time() - start_time) * 1000)
            
            # Add processing time to results
            if results:
                for result in results:
                    result.processing_time_ms = processing_time_ms
            
            return EnhancedSpeechToTextResponse(
                success=True,
                results=results,
                metadata={
                    "processing_time_ms": processing_time_ms,
                    "recognition_mode": request.recognition_mode,
                    "has_diarization": request.diarization.enable if request.diarization else False,
                    "has_code_blocks": request.code_block_recognition.enable if request.code_block_recognition else False,
                    "word_count": sum(len(r.transcript.split()) for r in results) if results else 0
                }
            )
        except Exception as e:
            logger.error(f"Error in enhanced speech-to-text conversion: {str(e)}", exc_info=True)
            return EnhancedSpeechToTextResponse(
                success=False,
                error=str(e)
            )
            
    def _extract_code_blocks(self, result, languages: List[str]) -> List[CodeBlock]:
        """Extract code blocks from recognition result using pattern matching"""
        code_blocks = []
        alternatives = result.alternatives[0]
        transcript = alternatives.transcript.lower()
        
        # Look for code blocks in specified languages
        for language in languages:
            if language not in self.code_patterns:
                continue
                
            patterns = self.code_patterns[language]
            for pattern, block_type in patterns:
                matches = list(re.finditer(pattern, transcript))
                for match in matches:
                    code_blocks.append(CodeBlock(
                        code=match.group(0),
                        language=language,
                        confidence=alternatives.confidence,
                        formatted_code=match.group(0)  # Basic formatting for now
                    ))
        
        return code_blocks if code_blocks else None
    
    def _extract_speaker_segments(self, result) -> List[SpeakerSegment]:
        """Extract speaker segments from diarized recognition result"""
        segments = []
        if not hasattr(result, 'speaker_tags'):
            return None
        
        words = result.alternatives[0].words
        current_speaker = None
        current_segment = None
        
        for word_info in words:
            if not hasattr(word_info, 'speaker_tag'):
                continue
                
            speaker_tag = f"speaker_{word_info.speaker_tag}"
            
            if speaker_tag != current_speaker:
                # Save the previous segment if it exists
                if current_segment:
                    segments.append(SpeakerSegment(
                        speaker_id=current_speaker,
                        content=" ".join(current_segment["words"]),
                        start_time_ms=int(current_segment["start_time"] * 1000),
                        end_time_ms=int(current_segment["end_time"] * 1000)
                    ))
                    
                # Start a new segment
                current_speaker = speaker_tag
                current_segment = {
                    "words": [word_info.word],
                    "start_time": word_info.start_time.total_seconds(),
                    "end_time": word_info.end_time.total_seconds()
                }
            else:
                # Add to current segment
                current_segment["words"].append(word_info.word)
                current_segment["end_time"] = word_info.end_time.total_seconds()
        
        # Add the last segment
        if current_segment:
            segments.append(SpeakerSegment(
                speaker_id=current_speaker,
                content=" ".join(current_segment["words"]),
                start_time_ms=int(current_segment["start_time"] * 1000),
                end_time_ms=int(current_segment["end_time"] * 1000)
            ))
        
        return segments if segments else None
    
    def _prepare_speech_contexts(self, request: EnhancedSpeechToTextRequest) -> List[speech.SpeechContext]:
        """Prepare speech recognition contexts based on settings"""
        contexts = []
        
        # Add mode-specific phrases
        if request.recognition_mode in ["code_focused", "pair_programming"]:
            contexts.append(speech.SpeechContext(
                phrases=[
                    "for loop", "while loop", "if statement", "function",
                    "variable", "array", "object", "class", "method",
                    "import", "export", "return", "async", "await",
                    "try catch", "exception", "error handling"
                ],
                boost=15.0
            ))
        
        # Add programming language specific phrases
        if request.code_block_recognition and request.code_block_recognition.enable:
            for lang in request.code_block_recognition.programming_languages:
                if lang in self.code_patterns:
                    phrases = [pattern[1] for pattern in self.code_patterns[lang]]
                    contexts.append(speech.SpeechContext(
                        phrases=phrases,
                        boost=10.0
                    ))
        
        # Add user context phrases
        if request.context_phrases:
            contexts.append(speech.SpeechContext(
                phrases=request.context_phrases,
                boost=20.0
            ))
        
        return contexts
        
    async def _create_speech_contexts(
        self, 
        mode: str,
        user_id: Optional[str] = None,
        additional_phrases: Optional[List[str]] = None
    ) -> List[speech.SpeechContext]:
        """
        Create speech contexts based on recognition mode
        
        Args:
            mode: Recognition mode (general, code_focused, pair_programming)
            user_id: Optional user ID for personalized terms
            additional_phrases: Optional additional phrases to boost
            
        Returns:
            List of speech contexts
        """
        # Start with the base contexts from the parent class
        speech_contexts = [
            speech.SpeechContext(
                phrases=[
                    # Base programming keywords
                    "for loop", "while loop", "if statement", "function", "variable", 
                    "algorithm", "complexity", "time complexity", "space complexity",
                    "equals", "increment", "decrement", "iteration", "array", "list"
                ],
                boost=10.0
            )
        ]
        
        # Add more contexts based on the mode
        if mode == "code_focused":
            speech_contexts.extend([
                speech.SpeechContext(
                    phrases=[
                        # More detailed programming concepts
                        "function declaration", "variable declaration", "class definition",
                        "import statement", "export statement", "return statement", "assignment",
                        "conditional", "ternary", "binary search", "iterate", "recursion",
                        "async", "await", "promise", "callback", "event loop", "garbage collection",
                        "memory leak", "time complexity", "space complexity", "dynamic programming"
                    ],
                    boost=12.0
                ),
                speech.SpeechContext(
                    phrases=[
                        # Language-specific keywords for Python
                        "def", "class", "import", "from", "try", "except", "finally", "with",
                        "as", "yield", "lambda", "global", "nonlocal", "in", "is", "not",
                        "and", "or", "if", "elif", "else", "for", "while", "return", "break",
                        "continue", "pass", "assert", "raise", "del", "print", "input", "open"
                    ],
                    boost=11.0
                ),
                speech.SpeechContext(
                    phrases=[
                        # Language-specific keywords for JavaScript
                        "const", "let", "var", "function", "return", "if", "else", "for", "while",
                        "do", "switch", "case", "default", "break", "continue", "try", "catch",
                        "finally", "throw", "class", "extends", "constructor", "super", "this",
                        "new", "delete", "typeof", "instanceof", "in", "of", "import", "export",
                        "default", "from", "as", "async", "await", "yield", "null", "undefined"
                    ],
                    boost=11.0
                ),
                speech.SpeechContext(
                    phrases=[
                        # Common operators and symbols in code
                        "plus", "minus", "times", "divide", "modulo", "equals", "equals equals",
                        "triple equals", "not equals", "less than", "greater than", "less than or equal",
                        "greater than or equal", "and", "or", "not", "bitwise and", "bitwise or",
                        "bitwise not", "bitwise xor", "left shift", "right shift", "plus plus",
                        "minus minus", "plus equals", "minus equals", "times equals", "divide equals",
                        "modulo equals"
                    ],
                    boost=13.0
                )
            ])
        elif mode == "pair_programming":
            speech_contexts.extend([
                speech.SpeechContext(
                    phrases=[
                        # Collaboration-specific terms
                        "pull request", "merge", "commit", "push", "branch", "repository",
                        "git", "github", "gitlab", "bitbucket", "clone", "fetch", "rebase",
                        "conflict", "check out", "stage", "add", "stash", "pop", "code review",
                        "comment", "suggestion", "approve", "reject", "test", "build", "deploy",
                        "CI/CD", "pipeline", "workflow", "ticket", "issue", "bug", "feature",
                        "task", "story", "epic", "sprint", "backlog", "standup", "retrospective"
                    ],
                    boost=10.0
                ),
                speech.SpeechContext(
                    phrases=[
                        # Collaborative coding phrases
                        "take a look at this", "what do you think", "can you see", "check this out",
                        "let me show you", "I think we should", "how about", "what if we",
                        "does this work", "is this right", "do you agree", "let's try", 
                        "can you explain", "I don't understand", "that makes sense",
                        "move to line", "add a comment", "delete this", "change this to",
                        "try running it", "test this", "debug it", "console log", "print statement"
                    ],
                    boost=9.0
                )
            ])
        
        # Add global technical terms if available
        if self.user_technical_terms.get("global"):
            global_terms = self.user_technical_terms["global"]
            speech_contexts.append(speech.SpeechContext(
                phrases=global_terms,
                boost=11.0
            ))
        
        # Add user-specific technical terms if user_id is provided
        if user_id and user_id in self.user_technical_terms.get("user_specific", {}):
            user_terms = self.user_technical_terms["user_specific"][user_id]
            speech_contexts.append(speech.SpeechContext(
                phrases=user_terms,
                boost=12.0
            ))
            
        # Add additional context phrases if provided
        if additional_phrases:
            speech_contexts.append(speech.SpeechContext(
                phrases=additional_phrases,
                boost=13.0  # Highest boost for explicitly provided phrases
            ))
            
        return speech_contexts
        
    async def _process_recognition_results(
        self,
        response,
        recognize_code_blocks: bool = False,
        code_formatting: bool = False,
        programming_languages: List[str] = ["python", "javascript"],
        has_diarization: bool = False
    ) -> List[EnhancedTranscriptionResult]:
        """
        Process speech recognition results into enhanced format
        
        Args:
            response: Raw recognition response
            recognize_code_blocks: Whether to detect code blocks
            code_formatting: Whether to format detected code blocks
            programming_languages: Programming languages to prioritize
            has_diarization: Whether diarization was enabled
            
        Returns:
            List of enhanced transcription results
        """
        results = []
        
        # Extract all alternatives with position info
        all_alternatives = []
        all_segments = []
        
        # Process all results
        for i, result in enumerate(response.results):
            for j, alternative in enumerate(result.alternatives):
                # Extract transcript text
                transcript = alternative.transcript.strip()
                confidence = alternative.confidence
                
                # Store all alternatives with position info
                all_alternatives.append({
                    "transcript": transcript,
                    "confidence": confidence,
                    "segment": i,
                    "alternative_rank": j,
                    "words": alternative.words if hasattr(alternative, 'words') else []
                })
                
                # Only store the best alternative for each segment
                if j == 0:  # First alternative has highest confidence
                    all_segments.append({
                        "transcript": transcript,
                        "confidence": confidence,
                        "segment_index": i,
                        "words": alternative.words if hasattr(alternative, 'words') else []
                    })
        
        # If we have results, combine and enhance them
        if all_segments:
            # Sort segments by position
            good_segments = sorted(all_segments, key=lambda x: x["segment_index"])
            
            # Combine the segments into a full transcript
            segments_text = []
            for i, segment in enumerate(good_segments):
                text = segment["transcript"]
                
                # Connect segments properly
                if i > 0:
                    prev_text = good_segments[i-1]["transcript"]
                    
                    # Smart spacing based on context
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
            
            # Process speaker diarization if enabled
            speaker_segments = None
            if has_diarization and hasattr(response.results[0], 'alternatives') and hasattr(response.results[0].alternatives[0], 'words'):
                speaker_segments = await self._process_speaker_diarization(good_segments)
            
            # Detect code blocks if enabled
            code_blocks = None
            if recognize_code_blocks:
                code_blocks = await self._detect_code_blocks(
                    full_transcript, 
                    programming_languages,
                    code_formatting
                )
            
            # Create the enhanced result
            enhanced_result = EnhancedTranscriptionResult(
                transcript=full_transcript,
                confidence=weighted_confidence,
                code_blocks=code_blocks,
                speaker_segments=speaker_segments,
                ai_corrected=False
            )
            
            results.append(enhanced_result)
        
        # If no results were found, return empty list
        return results
        
    async def _detect_code_blocks(
        self, 
        transcript: str,
        programming_languages: List[str],
        apply_formatting: bool = False
    ) -> List[CodeBlock]:
        """
        Detect code blocks in the transcript
        
        Args:
            transcript: The full transcript text
            programming_languages: Programming languages to prioritize
            apply_formatting: Whether to format detected code blocks
            
        Returns:
            List of detected code blocks
        """
        code_blocks = []
        
        # Check for explicit code block indicators
        # These are phrases people commonly use when explaining code verbally
        code_block_indicators = [
            (r'let me write some code[:\s]+([^.;!?]*[.;!?])', 1),
            (r'here\'s the code[:\s]+([^.;!?]*[.;!?])', 1),
            (r'consider this code[:\s]+([^.;!?]*[.;!?])', 1),
            (r'let me show you[:\s]+([^.;!?]*[.;!?])', 1),
            (r'for example[:\s]+([^.;!?]*[.;!?])', 1),
            (r'the code would be[:\s]+([^.;!?]*[.;!?])', 1)
        ]
        
        for pattern, group in code_block_indicators:
            matches = re.finditer(pattern, transcript, re.IGNORECASE)
            for match in matches:
                potential_code = match.group(group).strip()
                if len(potential_code) >= 10:  # Minimum sensible code length
                    language = await self._detect_programming_language(potential_code, programming_languages)
                    code_blocks.append(CodeBlock(
                        code=potential_code,
                        language=language,
                        confidence=0.7,  # Medium confidence for indicator-based detection
                        formatted_code=await self._format_code(potential_code, language) if apply_formatting else None
                    ))
        
        # Scan for code patterns by language
        patterns_to_check = []
        for lang in programming_languages:
            if lang in self.code_patterns:
                patterns_to_check.extend([(pattern, desc, lang) for pattern, desc in self.code_patterns[lang]])
        
        # Also check general patterns
        patterns_to_check.extend([(pattern, desc, "unknown") for pattern, desc in self.code_patterns["general"]])
        
        # Find regions with high code pattern density
        pattern_matches = []
        for pattern, desc, lang in patterns_to_check:
            for match in re.finditer(pattern, transcript, re.MULTILINE):
                pattern_matches.append({
                    "start": match.start(),
                    "end": match.end(),
                    "text": match.group(0),
                    "language": lang,
                    "description": desc
                })
        
        # Sort matches by position
        pattern_matches.sort(key=lambda x: x["start"])
        
        # Identify regions with high pattern density
        if pattern_matches:
            # Group nearby matches as potential code blocks
            potential_blocks = []
            current_block = {"matches": [pattern_matches[0]], "start": pattern_matches[0]["start"], "end": pattern_matches[0]["end"]}
            
            for i in range(1, len(pattern_matches)):
                current_match = pattern_matches[i]
                # If this match is close to the previous block, extend the block
                if current_match["start"] - current_block["end"] < 100:  # 100 chars is proximity threshold
                    current_block["matches"].append(current_match)
                    current_block["end"] = max(current_block["end"], current_match["end"])
                else:
                    # Start a new block
                    if len(current_block["matches"]) >= 2:  # Require at least 2 patterns to form a block
                        potential_blocks.append(current_block)
                    current_block = {"matches": [current_match], "start": current_match["start"], "end": current_match["end"]}
            
            # Don't forget the last block
            if len(current_block["matches"]) >= 2:
                potential_blocks.append(current_block)
            
            # Convert potential blocks to code blocks
            for block in potential_blocks:
                # Extract the text from the transcript
                block_text = transcript[block["start"]:block["end"]]
                
                # Count languages in this block to determine the most likely one
                lang_counts = {}
                for match in block["matches"]:
                    if match["language"] != "unknown":
                        lang_counts[match["language"]] = lang_counts.get(match["language"], 0) + 1
                
                # Determine the most likely language
                language = max(lang_counts.items(), key=lambda x: x[1])[0] if lang_counts else "unknown"
                
                # Calculate confidence based on pattern density
                pattern_density = len(block["matches"]) / len(block_text) if block_text else 0
                confidence = min(0.95, 0.5 + pattern_density * 100)  # Scale density to confidence
                
                code_blocks.append(CodeBlock(
                    code=block_text,
                    language=language,
                    confidence=confidence,
                    formatted_code=await self._format_code(block_text, language) if apply_formatting else None
                ))
        
        return code_blocks if code_blocks else None
        
    async def _detect_programming_language(
        self, 
        code: str,
        preferred_languages: List[str]
    ) -> str:
        """
        Detect the programming language of a code block
        
        Args:
            code: The code to analyze
            preferred_languages: List of languages to prioritize
            
        Returns:
            Detected programming language or None
        """
        # Simple language detection based on keywords and syntax
        language_scores = {}
        
        for lang in preferred_languages:
            if lang in self.code_patterns:
                score = 0
                for pattern, _ in self.code_patterns[lang]:
                    matches = re.findall(pattern, code)
                    score += len(matches)
                language_scores[lang] = score
        
        # If we have scores, return the language with the highest score
        if language_scores:
            best_language = max(language_scores.items(), key=lambda x: x[1])
            if best_language[1] > 0:  # Must have at least one pattern match
                return best_language[0]
        
        # Check for common language indicators
        if "def " in code or "import " in code or "class " in code and ": " in code:
            return "python"
        if "function " in code or "const " in code or "let " in code or "var " in code:
            return "javascript"
        if "public class " in code or "private " in code or "protected " in code:
            return "java"
        
        return None
        
    async def _format_code(self, code: str, language: Optional[str]) -> Optional[str]:
        """
        Format code according to language conventions
        
        Args:
            code: The code to format
            language: The programming language
            
        Returns:
            Formatted code or None
        """
        if not language:
            return None
            
        # This is a placeholder for code formatting
        # In a production system, you would integrate with formatters like Black, Prettier, etc.
        # For now, we'll just clean up obvious issues
        
        formatted_code = code
        
        # Handle indentation
        lines = formatted_code.split('\n')
        if language == "python":
            # For Python, preserve indentation but standardize it
            result_lines = []
            current_indent = 0
            for line in lines:
                stripped = line.lstrip()
                if stripped and stripped[0] not in ["#", " "]:
                    # Detect indent level changes
                    if stripped.endswith(":"):
                        result_lines.append(" " * (4 * current_indent) + stripped)
                        current_indent += 1
                    else:
                        result_lines.append(" " * (4 * current_indent) + stripped)
                else:
                    result_lines.append(line)
            formatted_code = "\n".join(result_lines)
        
        elif language in ["javascript", "typescript", "java"]:
            # For C-style languages, apply simple brace-based formatting
            # This is very simplified and would be replaced with a real formatter
            result_lines = []
            current_indent = 0
            for line in lines:
                stripped = line.strip()
                if stripped.endswith("{"):
                    result_lines.append(" " * (2 * current_indent) + stripped)
                    current_indent += 1
                elif stripped.startswith("}"):
                    current_indent = max(0, current_indent - 1)
                    result_lines.append(" " * (2 * current_indent) + stripped)
                else:
                    result_lines.append(" " * (2 * current_indent) + stripped)
            formatted_code = "\n".join(result_lines)
        
        return formatted_code
    
    def clean_markdown_for_tts(self, text: str) -> str:
        """
        Remove markdown formatting that would be spoken literally by TTS
        
        Args:
            text: The markdown text to clean
            
        Returns:
            Cleaned text without markdown formatting
        """
        import re
        
        # Remove bold/italic markers
        text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)  # Bold
        text = re.sub(r'\*(.*?)\*', r'\1', text)       # Italic
        
        # Remove backticks for code
        text = re.sub(r'`(.*?)`', r'\1', text)         # Inline code
        
        # Remove code block markers
        text = re.sub(r'```[\w]*\n', '', text)         # Opening code block
        text = re.sub(r'```', '', text)                # Closing code block
        
        # Remove hashtags for headers but keep the text
        text = re.sub(r'#{1,6}\s+(.+)', r'\1', text)
        
        # Handle markdown links [text](url) -> text
        text = re.sub(r'\[(.*?)\]\(.*?\)', r'\1', text)
        
        # Remove HTML tags
        text = re.sub(r'<[^>]*>', '', text)
        
        return text.strip()
        
    async def text_to_speech(
        self, 
        text: str,
        language_code: str = "en-US", 
        voice_name: str = "en-US-Standard-C",
        speaking_rate: float = 1.0,
        clean_markdown: bool = True
    ):
        """
        Convert text to speech with enhanced voice quality
        
        Args:
            text: Text to convert to speech
            language_code: Language code (default: en-US)
            voice_name: Voice name (default: en-US-Standard-C)
            speaking_rate: Speaking rate (default: 1.0)
            clean_markdown: Whether to clean markdown formatting (default: True)
            
        Returns:
            Dictionary with audio content in base64 encoding
        """
        try:
            # Clean markdown formatting if requested
            if clean_markdown:
                cleaned_text = self.clean_markdown_for_tts(text)
            else:
                cleaned_text = text
                
            # Configure voice
            voice = texttospeech.VoiceSelectionParams(
                language_code=language_code,
                name=voice_name
            )
            
            # Configure audio
            audio_config = texttospeech.AudioConfig(
                audio_encoding=texttospeech.AudioEncoding.MP3,
                speaking_rate=speaking_rate
            )
            
            # Configure synthesis input
            synthesis_input = texttospeech.SynthesisInput(text=cleaned_text)
            
            # Generate speech
            response = self.tts_client.synthesize_speech(
                input=synthesis_input,
                voice=voice,
                audio_config=audio_config
            )
            
            # Encode audio content
            audio_base64 = base64.b64encode(response.audio_content).decode("utf-8")
            
            return {
                "success": True,
                "audio_content": audio_base64,
                "audio_format": "mp3"
            }
        except Exception as e:
            logger.error(f"Error in enhanced text-to-speech conversion: {str(e)}", exc_info=True)
            return {
                "success": False,
                "error": str(e)
            }

# Create a singleton instance
enhanced_voice_service = EnhancedVoiceService()
