# Voice Integration Documentation

## Overview

The Voice Integration module in Mitra enables speech-to-text and text-to-speech capabilities, allowing users to interact with the AI assistant using their voice. This module is built on top of Google Cloud's Speech-to-Text and Text-to-Speech APIs, with enhanced features for technical programming conversations.

## Features

- **Speech-to-Text**: Convert user's voice recordings to text with enhanced technical term recognition
- **Text-to-Speech**: Convert AI responses to natural-sounding speech
- **Voice Interaction**: Complete voice-based conversation flow with the AI assistant
- **Multiple Voices**: Support for different voices, languages, and speaking rates
- **Technical Term Recognition**: Optimized for programming discussions and code explanations
- **Continuous Speech Processing**: Intelligent merging of speech segments for smoother transcription
- **Audio Pre-processing**: Automatic audio enhancement for improved recognition accuracy

## API Endpoints

### 1. Speech-to-Text

```http
POST /voice/stt
```

**Request Body:**
```json
{
  "audio_content": "[base64-encoded audio]",
  "language_code": "en-US",
  "enable_ai_correction": true
}
```

**Response:**
```json
{
  "success": true,
  "ai_correction_applied": true,
  "results": [
    {
      "transcript": "for(int i=0; i<n; i++) { sum += arr[i]; }",
      "confidence": 0.92,
      "ai_corrected": true,
      "original_transcript": "for int i equals zero i less than n i plus plus open curly brace sum plus equals array i close curly brace"
    },
    {
      "transcript": "for int i equals zero i less than n i plus plus open curly brace sum plus equals array i close curly brace",
      "confidence": 0.87
    }
  ]
}
```

### 2. Text-to-Speech

```http
POST /voice/tts
```

**Request Body:**
```json
{
  "text": "To solve this problem, you need to first understand the algorithm...",
  "language_code": "en-US",
  "voice_name": "en-US-Standard-C",
  "speaking_rate": 1.0
}
```

**Response:**
```json
{
  "success": true,
  "audio_content": "[base64-encoded audio]",
  "audio_format": "mp3"
}
```

### 3. Voice Interaction (Complete Flow)

```http
POST /voice/interaction
```

**Request Body:**
```json
{
  "audio_content": "[base64-encoded audio]",
  "language_code": "en-US",
  "question_id": 1,
  "session_id": "abc123"
}
```

**Response:**
```json
{
  "success": true,
  "text_response": "To solve the two sum problem, you can use a hash map...",
  "audio_content": "[base64-encoded audio]",
  "audio_format": "mp3"
}
```

### 4. List Available Voices

```http
POST /voice/voices
```

**Request Body:**
```json
{
  "language_code": "en-US"  // Optional
}
```

**Response:**
```json
{
  "success": true,
  "voices": [
    {
      "name": "en-US-Standard-A",
      "gender": "MALE",
      "language_codes": ["en-US"],
      "natural_sample_rate_hertz": 24000
    },
    // More voices...
  ]
}
```

## Implementation Details

### Technologies Used

- **Google Cloud Speech-to-Text**: For converting audio to text
- **Google Cloud Text-to-Speech**: For converting text to audio
- **FastAPI**: For API endpoints
- **Pydantic**: For request/response validation

### Authentication

The integration uses Google Cloud service account credentials stored in `key.json` at the project root. The path to this file is configured in the `.env` file using the `GOOGLE_APPLICATION_CREDENTIALS` environment variable.

### Audio Format Support

- **Speech-to-Text**: Supports LINEAR16, FLAC, MP3, and other formats
- **Text-to-Speech**: Returns audio in MP3 format by default

### Technical Speech Recognition Enhancements

- **Advanced Speech Model**: Uses Google's "latest_long" model for improved context understanding
- **Programming Terminology**: Enhanced recognition of over 100 programming terms and syntax
- **Smart Transcript Combination**: Intelligently merges speech segments for continuous explanations
- **Audio Pre-processing**: Automatic normalization and noise reduction for clearer speech input
- **Confidence Boosting**: Specialized handling for technical content to improve recognition confidence
- **Context Preservation**: Maintains continuity across technical explanations and code descriptions

### AI-Enhanced Technical Speech Recognition

The Voice Integration module now includes an AI-based post-processing step that dramatically improves recognition of programming terminology and code syntax.

#### How It Works

1. **Speech-to-Text**: Raw audio is first processed using Google Cloud Speech-to-Text
2. **AI Correction**: The raw transcript is sent to Gemini AI for correction of technical terms and code syntax
3. **Result Combination**: Both the original and AI-corrected transcripts are returned to the client
4. **Confidence Scoring**: The system applies intelligent confidence scoring based on technical term recognition

#### Benefits

- **Improved Technical Term Recognition**: Properly converts spoken descriptions like "i equals 0" to "i = 0"
- **Code Syntax Formatting**: Correctly formats code constructs like loops and conditionals
- **Higher Accuracy for Programming Discussions**: Specifically tuned for technical programming conversations
- **Better User Experience**: Reduces frustration when explaining code verbally

#### Example

**Original Speech Recognition:**
```
for int i equals zero i less than n i plus plus sum plus equals array i
```

**AI-Corrected Result:**
```
for(int i = 0; i < n; i++) sum += arr[i];
```

#### Usage

To enable AI correction, set `enable_ai_correction: true` in the speech-to-text request.

### Audio Pre-processing

- **Automatic Normalization**: Adjusts audio levels to a consistent volume
- **Noise Reduction**: Removes background noise for clearer speech
- **Echo Cancellation**: Reduces echo for better audio quality
- **Sample Rate Conversion**: Converts audio to the required sample rate for processing
- **Channel Conversion**: Converts stereo audio to mono if necessary

## Testing

You can test the Voice Integration using the provided test script:

```bash
python test_voice.py
```

This interactive test script provides multiple testing options:

1. **Basic Tests**: Tests text-to-speech functionality and lists available voices
2. **Interactive Text-to-Speech**: Convert your own text to speech with custom voice and speaking rate
3. **Interactive Speech-to-Text**: Record audio from your microphone and convert it to text
4. **Full Voice Conversation**: Complete voice interaction flow (speech-to-text → AI processing → text-to-speech)

### Prerequisites for Interactive Testing

To use the interactive features, additional packages are required:
- sounddevice
- soundfile
- scipy
- numpy

These dependencies are included in the requirements.txt file.

### Interactive Testing Features

The test script includes several enhancements for a better testing experience:

1. **Customizable Recording Duration**: Set your preferred recording duration (1-60 seconds) during speech-to-text tests
2. **Language Selection**: Choose from multiple languages for speech recognition
3. **Voice Selection**: Test with different voice options for text-to-speech
4. **Diagnostic Tools**: Built-in system diagnostics to check microphone, Google Cloud credentials, and required packages
5. **Audio Visualization**: Real-time audio level visualization during recording
6. **Advanced Error Handling**: Detailed error information and troubleshooting suggestions

## Client-Side Integration

The frontend can integrate with the Voice API using the following approach:

1. **Recording Audio**: Use the MediaRecorder API in browsers
2. **Converting to Base64**: Convert the audio blob to base64
3. **Sending to API**: Send to the appropriate endpoint
4. **Playing Audio Response**: Use the Audio API to play the response

## Customization

The following aspects can be customized:

- **Voice Selection**: Choose from various voices with different genders and accents
- **Speaking Rate**: Adjust from 0.25 (slower) to 4.0 (faster)
- **Language**: Support for multiple languages based on Google Cloud capabilities
