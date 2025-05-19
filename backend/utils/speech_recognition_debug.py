"""Utility for debugging speech recognition issues"""
import os
import json
import logging
import numpy as np
import soundfile as sf
from google.cloud import speech
import base64
from pathlib import Path

logger = logging.getLogger(__name__)

def analyze_recording_quality(file_path):
    """Analyze a recording to check for possible quality issues"""
    try:
        # Load the audio file
        data, samplerate = sf.read(file_path)
        
        # Basic audio quality checks
        duration = len(data) / samplerate
        max_amplitude = np.max(np.abs(data))
        mean_amplitude = np.mean(np.abs(data))
        percentile_10 = np.percentile(np.abs(data), 10)
        percentile_90 = np.percentile(np.abs(data), 90)
        dynamic_range = percentile_90 / (percentile_10 if percentile_10 > 0 else 0.001)
        
        # Check for clipping
        clipping_samples = np.sum(np.abs(data) > 0.95)
        clipping_percentage = clipping_samples / len(data) * 100
        
        # Check for silence
        silence_threshold = 0.01
        silent_samples = np.sum(np.abs(data) < silence_threshold)
        silence_percentage = silent_samples / len(data) * 100
        
        # Results
        results = {
            "file_path": file_path,
            "duration_seconds": duration,
            "sample_rate": samplerate,
            "max_amplitude": float(max_amplitude),
            "mean_amplitude": float(mean_amplitude),
            "dynamic_range": float(dynamic_range),
            "clipping_percentage": float(clipping_percentage),
            "silence_percentage": float(silence_percentage),
            "file_size_bytes": os.path.getsize(file_path)
        }
        
        # Quality assessment
        issues = []
        if clipping_percentage > 1:
            issues.append(f"Audio clipping detected ({clipping_percentage:.2f}% of samples)")
        if silence_percentage > 50:
            issues.append(f"High silence content ({silence_percentage:.2f}% of samples)")
        if max_amplitude < 0.1:
            issues.append("Very low amplitude - might be too quiet")
        if dynamic_range < 10:
            issues.append("Low dynamic range - might sound flat or over-compressed")
            
        results["quality_issues"] = issues
        results["quality_score"] = 10 - len(issues) * 2  # Simple scoring
        
        return results
    
    except Exception as e:
        logger.error(f"Error analyzing recording: {str(e)}")
        return {"error": str(e)}


async def test_recognition_with_variations(audio_file_path, language_code="en-US"):
    """Test different speech recognition configurations on the same audio"""
    try:
        from google.cloud import speech
        from utils.credentials import credential_manager
        import os
        
        # Ensure GOOGLE_APPLICATION_CREDENTIALS is set
        if not os.environ.get("GOOGLE_APPLICATION_CREDENTIALS"):
            script_dir = os.path.dirname(os.path.abspath(__file__))
            parent_dir = os.path.dirname(script_dir)
            key_path = os.path.join(parent_dir, "key.json")
            if os.path.exists(key_path):
                os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = key_path
                print(f"Set Google credentials path to: {key_path}")
        
        # Validate language code format
        if not language_code or "-" not in language_code:
            print(f"Warning: Invalid language code format. Using default 'en-US' instead of '{language_code}'")
            language_code = "en-US"
        
        # Get credentials for the speech client
        credentials = credential_manager.get_google_credentials()
        if not credentials:
            print("Error: Could not load Google credentials")
            return {"error": "No credentials available"}
            
        speech_client = speech.SpeechClient.from_service_account_info(credentials)
        
        # Read the audio file
        with open(audio_file_path, 'rb') as audio_file:
            content = audio_file.read()
        
        # Audio object - the same for all tests
        audio = speech.RecognitionAudio(content=content)
        
        # Test different configurations
        configs = [
            {
                "name": "Standard Configuration",                "config": speech.RecognitionConfig(
                    encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
                    sample_rate_hertz=16000,
                    language_code="en-US" if not language_code else language_code,
                    enable_automatic_punctuation=True,
                    model="default",
                    use_enhanced=False,
                    audio_channel_count=1,
                    enable_word_time_offsets=True
                )
            },
            {
                "name": "Enhanced Model",
                "config": speech.RecognitionConfig(
                    encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
                    sample_rate_hertz=16000,
                    language_code=language_code,
                    enable_automatic_punctuation=True,
                    model="latest_long",
                    use_enhanced=True,
                    audio_channel_count=1
                )
            },
            {
                "name": "Without Automatic Punctuation",
                "config": speech.RecognitionConfig(
                    encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
                    sample_rate_hertz=16000,
                    language_code=language_code,
                    enable_automatic_punctuation=False,
                    model="default",
                    audio_channel_count=1
                )
            },
            {
                "name": "With Video Model",
                "config": speech.RecognitionConfig(
                    encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
                    sample_rate_hertz=16000,
                    language_code=language_code,
                    enable_automatic_punctuation=True,
                    model="video",
                    audio_channel_count=1
                )
            }
        ]
        
        results = []
        
        # Test each configuration
        for config_info in configs:
            try:
                print(f"\nTesting configuration: {config_info['name']}")
                response = speech_client.recognize(config=config_info["config"], audio=audio)
                
                # Process results
                transcripts = []
                for result in response.results:
                    for alternative in result.alternatives:
                        transcripts.append({
                            "transcript": alternative.transcript,
                            "confidence": alternative.confidence
                        })
                
                config_result = {
                    "configuration": config_info["name"],
                    "transcripts": transcripts,
                    "success": len(transcripts) > 0
                }
                
                # Print results
                if transcripts:
                    print(f"Results for {config_info['name']}:")
                    for i, t in enumerate(transcripts):
                        print(f"  {i+1}. {t['transcript']} (confidence: {t['confidence']:.2f})")
                else:
                    print(f"No transcription results for {config_info['name']}")
                
                results.append(config_result)
                
            except Exception as e:
                print(f"Error testing {config_info['name']}: {str(e)}")
                results.append({
                    "configuration": config_info["name"],
                    "error": str(e),
                    "success": False
                })
        
        # Save results to file
        output_file = os.path.splitext(audio_file_path)[0] + "_recognition_tests.json"
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2)
        
        print(f"\nDetailed test results saved to {output_file}")
        return results
        
    except Exception as e:
        print(f"Error in test_recognition_with_variations: {str(e)}")
        return {"error": str(e)}
