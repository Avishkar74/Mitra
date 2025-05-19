import React, { useState, useEffect, useRef } from 'react';
import type { FC } from 'react';

/**
 * EnhancedVoiceRecognition Component
 * 
 * A React component that provides real-time voice recognition with
 * code block detection and speaker diarization features using WebSockets.
 */
interface CodeBlock {
  language: string;
  code: string;
  formatted_code?: string;
  confidence: number;
}

interface SpeakerSegment {
  speaker_id: string;
  content: string;
  start_time_ms?: number;
  end_time_ms?: number;
}

interface EnhancedVoiceRecognitionProps {
  onResult: (transcript: string) => void;
  onCodeBlock: (code: string, language?: string, confidence?: number) => void;
  onSpeakerChange: (speaker: string, startTime?: number, endTime?: number) => void;
  onError: (error: Error) => void;
}

const EnhancedVoiceRecognition: FC<EnhancedVoiceRecognitionProps> = ({
  onResult,
  onCodeBlock,
  onSpeakerChange,
  onError
}) => {
  const [isRecording, setIsRecording] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [blocks, setBlocks] = useState<CodeBlock[]>([]);
  const [segments, setSegments] = useState<SpeakerSegment[]>([]);
  const webSocketRef = useRef<WebSocket | null>(null);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<Blob[]>([]);

  const handleError = (message: string) => {
    setErrorMessage(message);
    onError(new Error(message));
  };
  const handleWebSocketMessage = (data: Record<string, any>) => {
    if (data.type === 'transcript') {
      onResult(data.text);
    } else if (data.type === 'code_block') {
      onCodeBlock(data.code, data.language, data.confidence);
      setBlocks(prev => [...prev, data as CodeBlock]);
    } else if (data.type === 'speaker_change') {
      onSpeakerChange(
        data.speaker_id, 
        data.start_time_ms, 
        data.end_time_ms
      );
      setSegments(prev => [...prev, data as SpeakerSegment]);
    }
  };
  const processAudioChunk = (chunk: Blob) => {
    const reader = new FileReader();
    reader.onload = () => {
      if (reader.result && typeof reader.result === 'string') {
        try {
          const base64Audio = reader.result.split(',')[1];
          if (webSocketRef.current && webSocketRef.current.readyState === WebSocket.OPEN) {
            webSocketRef.current.send(JSON.stringify({ audio: base64Audio }));
          } else {
            const errorMsg = 'WebSocket is not connected';
            setErrorMessage(errorMsg);
            onError(new Error(errorMsg));
          }
        } catch (error) {
          const errorMsg = error instanceof Error ? error.message : 'Error processing audio chunk';
          setErrorMessage(errorMsg);
          onError(new Error(errorMsg));
        }
      }
    };
    reader.readAsDataURL(chunk);
  };

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const mediaRecorder = new MediaRecorder(stream);
      mediaRecorderRef.current = mediaRecorder;
      
      mediaRecorder.ondataavailable = (event) => {
        chunksRef.current.push(event.data);
        processAudioChunk(event.data);
      };
      
      mediaRecorder.start(100);
      setIsRecording(true);
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Unknown error occurred';
      setErrorMessage(errorMessage);
      onError(new Error(errorMessage));
    }
  };
  
  // Stop recording
  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
    }
  };
  
  // Initialize WebSocket on component mount
  useEffect(() => {
    const initWebSocket = () => {
      const ws = new WebSocket(
        `${window.location.protocol === 'https:' ? 'wss:' : 'ws:'}//${window.location.host}/voice/enhanced/stt/realtime`
      );
      
      ws.onopen = () => {
        console.log('WebSocket connection established');
      };
      
      ws.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data);
          handleWebSocketMessage(message);
        } catch (error) {
          console.error('Error parsing WebSocket message:', error);
        }
      };
      
      ws.onclose = () => {
        console.log('WebSocket connection closed');
        
        // Attempt to reconnect after a delay
        setTimeout(() => {
          initWebSocket();
        }, 2000);
      };
      
      ws.onerror = (error) => {
        console.error('WebSocket error:', error);
        handleError('WebSocket connection error');
      };
      
      webSocketRef.current = ws;
    };
    
    initWebSocket();
    
    return () => {
      // Clean up WebSocket on component unmount
      if (webSocketRef.current) {
        webSocketRef.current.close();
      }
      
      // Stop recording if active
      if (mediaRecorderRef.current && isRecording) {
        mediaRecorderRef.current.stop();
      }
    };
  }, []);
  
  return (
    <div className="enhanced-voice-recognition">
      <div className="status-indicator">
        Status: <span className={`status-${isRecording ? 'recording' : 'idle'}`}>{isRecording ? 'Recording' : 'Idle'}</span>
      </div>
      
      <div className="controls">
        <button 
          onClick={isRecording ? stopRecording : startRecording}
          disabled={false}
          className={isRecording ? 'stop-button' : 'start-button'}
        >
          {isRecording ? 'Stop Recording' : 'Start Recording'}
        </button>
      </div>
      
      {errorMessage && (
        <div className="error-message">
          {errorMessage}
        </div>
      )}

      {blocks.map((block, index) => (
        <div key={index} className="code-block">
          <span className="language">{block.language || 'Unknown'}</span>
          <span className="confidence">{Math.round(block.confidence * 100)}% confidence</span>
          <code>{block.formatted_code || block.code}</code>
        </div>
      ))}
      
      {segments.map((segment, index) => (
        <div key={index} className="speaker-segment">
          <div className="speaker-header">
            <span className="speaker-id">{segment.speaker_id}</span>
            {segment.start_time_ms !== undefined && segment.end_time_ms !== undefined && (
              <span className="timestamp">
                {(segment.start_time_ms / 1000).toFixed(1)}s - {(segment.end_time_ms / 1000).toFixed(1)}s
              </span>
            )}
          </div>
          <div className="speaker-content">{segment.content}</div>
        </div>
      ))}
    </div>
  );
};

export default EnhancedVoiceRecognition;
