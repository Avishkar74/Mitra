# Enhanced Voice Recognition Integration Guide

This guide provides detailed instructions for integrating Mitra's Enhanced Voice Recognition service into frontend applications. The enhanced voice features include code block recognition, speaker diarization, and real-time feedback through WebSockets.

## Table of Contents

1. [Overview](#overview)
2. [Features](#features)
3. [Prerequisites](#prerequisites)
4. [Backend Setup](#backend-setup)
5. [Frontend Integration](#frontend-integration)
   - [WebSocket API](#websocket-api)
   - [React Component](#react-component)
   - [Custom Implementation](#custom-implementation)
6. [Advanced Usage](#advanced-usage)
7. [Best Practices](#best-practices)
8. [Troubleshooting](#troubleshooting)

## Overview

The Enhanced Voice Recognition service extends the basic speech-to-text capabilities with specialized features for programming discussions and collaborative coding sessions. It uses a combination of Google Cloud Speech-to-Text, custom code pattern recognition, and AI-powered post-processing to provide accurate transcription of technical discussions.

## Features

- **Code Block Recognition**: Automatically identifies segments of speech containing code and formats them appropriately
- **Programming Language Detection**: Detects which programming language is being discussed
- **Speaker Diarization**: Differentiates between speakers in multi-person conversations
- **Real-time Feedback**: Provides immediate transcription results via WebSockets
- **AI Correction**: Post-processes transcriptions to correct technical terms
- **Contextual Enhancement**: Uses programming context to improve recognition quality

## Prerequisites

- Mitra backend server with voice integration module (v0.2.0+)
- Google Cloud Speech-to-Text API access
- Modern web browser with WebSocket and MediaRecorder support
- React 16.8+ (for React component integration)

## Backend Setup

1. Follow the [Environment Configuration](../backend/ENV_SETUP.md) guide to set up credentials
2. Install required packages: `pip install -r requirements.txt`
3. Start the backend server: `python main.py`
4. Verify the service is running: `http://localhost:8000/voice/enhanced/stt`

## Frontend Integration

### WebSocket API

The WebSocket API provides real-time speech recognition. Here's how to use it:

#### Connection Establishment

```javascript
// Connect to the WebSocket endpoint
const ws = new WebSocket('ws://localhost:8000/voice/enhanced/stt/realtime');

ws.onopen = () => {
  console.log('Connected to speech recognition service');
};

ws.onclose = () => {
  console.log('Connection closed');
};

ws.onerror = (error) => {
  console.error('WebSocket error:', error);
};
```

#### Sending Audio Data

```javascript
// Record audio and convert to base64
const audioBase64 = '...'; // Base64-encoded audio data

// Send to the server
ws.send(JSON.stringify({
  type: 'audio',
  audio: audioBase64,
  language_code: 'en-US',
  config: {
    enable_ai_correction: true,
    recognition_mode: 'code_focused',
    code_block_recognition: {
      enable: true,
      programming_languages: ['javascript', 'python'],
      format_code: true
    },
    diarization: {
      enable: true,
      min_speaker_count: 1,
      max_speaker_count: 2
    }
  }
}));
```

#### Handling Results

```javascript
ws.onmessage = (event) => {
  const message = JSON.parse(event.data);
  
  switch (message.type) {
    case 'result':
      if (message.success && message.results && message.results.length > 0) {
        const result = message.results[0];
        
        // Process transcription
        console.log('Transcript:', result.transcript);
        
        // Process code blocks
        if (result.code_blocks && result.code_blocks.length > 0) {
          console.log('Code blocks:', result.code_blocks);
        }
        
        // Process speaker segments
        if (result.speaker_segments && result.speaker_segments.length > 0) {
          console.log('Speaker segments:', result.speaker_segments);
        }
      }
      break;
      
    case 'status':
      console.log('Status:', message.status);
      break;
      
    case 'error':
      console.error('Error:', message.error);
      break;
  }
};
```

### React Component

We provide a ready-to-use React component for easy integration:

```jsx
import EnhancedVoiceRecognition from './components/EnhancedVoiceRecognition';

function App() {
  const handleResult = (result) => {
    console.log('Recognition result:', result);
  };

  const handleCodeBlock = (codeBlocks) => {
    console.log('Code blocks detected:', codeBlocks);
  };

  const handleError = (error) => {
    console.error('Recognition error:', error);
  };

  return (
    <div className="App">
      <h1>Voice Recognition Demo</h1>
      
      <EnhancedVoiceRecognition
        onResult={handleResult}
        onCodeBlock={handleCodeBlock}
        onError={handleError}
        recognitionMode="code_focused"
        enableAICorrection={true}
        programmingLanguages={['javascript', 'typescript', 'python']}
      />
    </div>
  );
}
```

### Custom Implementation

For a custom implementation, follow these steps:

1. **Initialize WebSocket connection**
   - Connect to the WebSocket endpoint
   - Handle connection events

2. **Set up audio recording**
   - Use the MediaRecorder API to capture audio
   - Convert audio chunks to base64

3. **Send audio for processing**
   - Format the WebSocket message with configuration options
   - Send the audio data

4. **Process and display results**
   - Parse incoming WebSocket messages
   - Extract transcription, code blocks, and speaker information
   - Update the UI accordingly

## Advanced Usage

### Session Continuation

To maintain context across multiple recordings:

```javascript
// Generate a session ID
const sessionId = `session-${Date.now()}`;

// Include in each request
ws.send(JSON.stringify({
  type: 'audio',
  audio: audioBase64,
  session_id: sessionId,
  // ...other config
}));
```

### Context Phrases

Improve recognition accuracy with context phrases:

```javascript
ws.send(JSON.stringify({
  // ...
  config: {
    // ...
    context_phrases: [
      'React', 'useState', 'useEffect', 'MongoDB', 'Express', 
      'Node.js', 'JavaScript', 'TypeScript'
    ]
  }
}));
```

### Clearing Session Cache

```javascript
ws.send(JSON.stringify({
  type: 'clear_session',
  session_id: sessionId
}));
```

## Best Practices

1. **Audio Quality**
   - Use a good quality microphone
   - Record in a quiet environment
   - Use a sample rate of 16kHz or higher

2. **Performance Optimization**
   - Keep audio chunks under 15 seconds
   - Balance between real-time feedback and accuracy
   - Use appropriate recognition mode for the context

3. **Error Handling**
   - Implement WebSocket reconnection logic
   - Handle network errors gracefully
   - Provide visual feedback to users during processing

4. **Privacy Considerations**
   - Obtain user consent before recording audio
   - Inform users about data processing and storage
   - Do not transmit sensitive information in speech

## Troubleshooting

| Issue | Solution |
|-------|----------|
| WebSocket connection fails | Check if backend server is running and accessible |
| No audio recording | Ensure microphone permissions are granted |
| Poor recognition accuracy | Try adjusting the recognition mode or adding context phrases |
| Code blocks not detected | Speak code syntax clearly and use "code focused" recognition mode |
| Speaker diarization issues | Ensure speakers have distinct voices and minimal overlapping speech |
| High latency | Reduce audio chunk duration and check network conditions |

For further assistance, refer to the [backend documentation](../backend/README.md) or open an issue on the project repository.
