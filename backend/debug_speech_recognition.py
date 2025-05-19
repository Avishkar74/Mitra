"""Debug script for speech recognition issues"""
import asyncio
import os
import json
import time
from pathlib import Path
from utils.speech_recognition_debug import analyze_recording_quality, test_recognition_with_variations

async def debug_speech_recognition():
    """Run comprehensive tests to debug speech recognition issues"""
    print("\n" + "="*70)
    print("MITRA SPEECH RECOGNITION DIAGNOSTICS")
    print("="*70)
    
    # Check if last recording exists
    raw_recording = "last_recording_raw.wav"
    enhanced_recording = "last_recording.wav"
    
    files_to_test = []
    
    if os.path.exists(raw_recording):
        files_to_test.append(raw_recording)
        print(f"✅ Found raw recording: {raw_recording}")
    else:
        print(f"❌ Raw recording not found: {raw_recording}")
    
    if os.path.exists(enhanced_recording):
        files_to_test.append(enhanced_recording)
        print(f"✅ Found enhanced recording: {enhanced_recording}")
    else:
        print(f"❌ Enhanced recording not found: {enhanced_recording}")
    
    if not files_to_test:
        print("\nNo recording files found to test. Please record audio first.")
        return
    
    # Analyze quality of each file
    print("\n" + "-"*70)
    print("AUDIO QUALITY ANALYSIS")
    print("-"*70)
    
    for file_path in files_to_test:
        print(f"\nAnalyzing {file_path}...")
        results = analyze_recording_quality(file_path)
        
        if "error" in results:
            print(f"Error analyzing {file_path}: {results['error']}")
            continue
        
        print(f"- Duration: {results['duration_seconds']:.2f} seconds")
        print(f"- Sample Rate: {results['sample_rate']} Hz")
        print(f"- Maximum Amplitude: {results['max_amplitude']:.4f}")
        print(f"- Mean Amplitude: {results['mean_amplitude']:.4f}")
        print(f"- Dynamic Range: {results['dynamic_range']:.2f}")
        print(f"- Clipping: {results['clipping_percentage']:.2f}%")
        print(f"- Silence: {results['silence_percentage']:.2f}%")
        
        if results['quality_issues']:
            print("\nPotential issues detected:")
            for issue in results['quality_issues']:
                print(f"⚠️ {issue}")
            print(f"\nQuality score: {results['quality_score']}/10")
        else:
            print("\n✅ No quality issues detected")
            print(f"Quality score: {results['quality_score']}/10")
            
        # Save results to file
        results_file = os.path.splitext(file_path)[0] + "_quality_analysis.json"
        with open(results_file, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"Detailed analysis saved to {results_file}")
    
    # Test recognition with different configurations
    print("\n" + "-"*70)
    print("TESTING DIFFERENT RECOGNITION CONFIGURATIONS")
    print("-"*70)
    
    for file_path in files_to_test:
        print(f"\nTesting recognition for {file_path}...")
        language_code = input("Enter language code to test (default: en-US): ") or "en-US"
        results = await test_recognition_with_variations(file_path, language_code)
        
        # Output comparison summary
        if isinstance(results, list):
            best_result = None
            best_confidence = 0
            
            print("\nSUMMARY OF RECOGNITION RESULTS:")
            for config_result in results:
                if not config_result.get("success", False):
                    continue
                    
                transcripts = config_result.get("transcripts", [])
                if not transcripts:
                    continue
                    
                # Get highest confidence transcript
                best_transcript = max(transcripts, key=lambda x: x.get("confidence", 0))
                conf = best_transcript.get("confidence", 0)
                
                if conf > best_confidence:
                    best_confidence = conf
                    best_result = {
                        "configuration": config_result.get("configuration"),
                        "transcript": best_transcript.get("transcript"),
                        "confidence": conf
                    }
            
            if best_result:
                print(f"\n🏆 Best result ({best_result['configuration']}, {best_result['confidence']:.2f}):")
                print(f"   \"{best_result['transcript']}\"")
            else:
                print("\n❌ No good recognition results found")

if __name__ == "__main__":
    asyncio.run(debug_speech_recognition())
