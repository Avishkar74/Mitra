#!/usr/bin/env python3
# test_gemini_voice_integration.py
import asyncio
import os
import base64
import json
import time
import unittest
from unittest import mock
from utils.voice import VoiceService
from utils.gemini import GeminiService

class TestGeminiVoiceIntegration(unittest.TestCase):
    """Test the integration of Gemini AI and Voice services"""
    
    def setUp(self):
        """Set up the test environment"""
        self.voice_service = VoiceService()
        self.gemini_service = GeminiService()
        
    async def async_setUp(self):
        """Async setup operations"""
        # Any async setup operations would go here
        pass
    
    async def async_tearDown(self):
        """Async teardown operations"""
        # Any async teardown operations would go here
        pass
    
    async def test_model_initialization(self):
        """Test that models initialize correctly"""
        # Verify that the models are initialized
        if not self.gemini_service.use_mock:
            self.assertIsNotNone(self.gemini_service.text_model)
            self.assertIsNotNone(self.gemini_service.code_model)
            print("✓ Gemini models initialized successfully")
        else:
            print("⚠ Using mock mode - skipping model initialization test")
    
    async def test_correct_stt_output_basic(self):
        """Test the STT correction with basic input"""
        # Test with a simple transcript
        transcript = "i equals zero while i is less than length of array"
        confidence = 0.75
        
        result = await self.gemini_service.correct_stt_output(transcript, confidence)
        
        self.assertIn("transcript", result)
        self.assertIn("confidence", result)
        self.assertIn("was_corrected", result)
        
        print(f"Original: '{transcript}'")
        print(f"Corrected: '{result['transcript']}'")
        print(f"Was corrected: {result['was_corrected']}")
    
    async def test_correct_stt_output_with_context(self):
        """Test the STT correction with programming context"""
        transcript = "create a function that implements quick sort algorithm"
        confidence = 0.8
        context = {
            "language": "Python",
            "technical_terms": ["quicksort", "pivot", "partition", "recursion"]
        }
        
        result = await self.gemini_service.correct_stt_output(transcript, confidence, context)
        
        self.assertIn("transcript", result)
        print(f"Original: '{transcript}'")
        print(f"Corrected: '{result['transcript']}'")
    
    async def test_voice_to_text_mock(self):
        """Test voice to text conversion with a mock audio file"""
        # This is a mock test - in a real test you would use an actual audio file
        with mock.patch.object(self.voice_service, 'speech_to_text', 
                              return_value={"success": True, "results": [
                                  {"transcript": "for i equals zero to length", "confidence": 0.85}
                              ]}):
            stt_result = await self.voice_service.speech_to_text(
                audio_content=b"mock_audio_content", 
                language_code="en-US"
            )
            
            if stt_result["success"]:
                best_transcript = stt_result["results"][0]["transcript"]
                confidence = stt_result["results"][0]["confidence"]
                
                # Now correct it with Gemini
                corrected = await self.gemini_service.correct_stt_output(
                    best_transcript, confidence
                )
                
                print(f"Mock STT: '{best_transcript}'")
                print(f"Corrected: '{corrected['transcript']}'")
                self.assertTrue("transcript" in corrected)
            else:
                self.fail("Mock STT failed")
    
    async def test_full_voice_ai_pipeline(self):
        """Test the full pipeline from voice → STT → Gemini correction → TTS"""
        # This is a mock end-to-end test
        # In a real scenario, this would use real audio input and output
        
        # Mock the speech-to-text step
        with mock.patch.object(self.voice_service, 'speech_to_text', 
                              return_value={"success": True, "results": [
                                  {"transcript": "explain how to implement binary search algorithm", "confidence": 0.82}
                              ]}):
            # Step 1: Convert speech to text
            stt_result = await self.voice_service.speech_to_text(
                audio_content=b"mock_audio_content", 
                language_code="en-US"
            )
            
            if not stt_result["success"]:
                self.fail("Speech-to-text step failed")
                
            best_transcript = stt_result["results"][0]["transcript"]
            confidence = stt_result["results"][0]["confidence"]
            
            # Step 2: Correct the transcript with Gemini
            corrected = await self.gemini_service.correct_stt_output(
                best_transcript, confidence
            )
            
            corrected_text = corrected["transcript"]
            print(f"Corrected query: '{corrected_text}'")
            
            # In a full implementation, you would:
            # 1. Send the corrected text to a response generation function
            # 2. Convert the response back to speech
            print("✓ Full voice AI pipeline test completed")


async def run_tests():
    """Run all the tests"""
    test_suite = TestGeminiVoiceIntegration()
    await test_suite.async_setUp()
    
    # Test methods to run
    test_methods = [
        test_suite.test_model_initialization,
        test_suite.test_correct_stt_output_basic,
        test_suite.test_correct_stt_output_with_context,
        test_suite.test_voice_to_text_mock,
        test_suite.test_full_voice_ai_pipeline
    ]
    
    # Run each test method
    test_results = []
    for test_method in test_methods:
        test_name = test_method.__name__
        print(f"\n{'=' * 50}\nRunning {test_name}...\n{'=' * 50}")
        try:
            await test_method()
            test_results.append((test_name, "PASS"))
            print(f"\n✅ {test_name} PASSED")
        except Exception as e:
            test_results.append((test_name, f"FAIL: {str(e)}"))
            print(f"\n❌ {test_name} FAILED: {str(e)}")
    
    await test_suite.async_tearDown()
    
    # Print summary
    print(f"\n{'=' * 50}\nTest Summary\n{'=' * 50}")
    for name, result in test_results:
        status = "✅" if "PASS" in result else "❌"
        print(f"{status} {name}: {result}")


if __name__ == "__main__":
    asyncio.run(run_tests())
