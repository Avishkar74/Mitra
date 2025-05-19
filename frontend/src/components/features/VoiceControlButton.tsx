import React, { useState, useEffect, useCallback } from 'react';
import { useWebSpeech } from '../../hooks/useWebSpeech';
import { FaMicrophone, FaMicrophoneSlash } from 'react-icons/fa';

interface VoiceControlButtonProps {
  /** Function called when a transcript is recognized */
  onTranscriptChange?: (transcript: string) => void;
  /** Function called when a final transcript is recognized and confirmed */
  onTranscriptComplete?: (transcript: string) => void;
  /** CSS class to apply to the button */
  className?: string;
  /** Button size variant */
  size?: 'sm' | 'md' | 'lg';
  /** Whether to display the transcript next to the button */
  showTranscript?: boolean;
}

/**
 * A button component that activates voice recognition using Web Speech API
 */
const VoiceControlButton: React.FC<VoiceControlButtonProps> = ({
  onTranscriptChange,
  onTranscriptComplete,
  className = '',
  size = 'md',
  showTranscript = false
}) => {
  const {
    isListening,
    transcript,
    startListening,
    stopListening,
    supportsSpeechRecognition,
    isFinal
  } = useWebSpeech();
  
  const [error, setError] = useState<string | null>(null);
  
  // Configure button size based on the size prop
  const sizeClasses = {
    sm: 'p-1.5 rounded-full',
    md: 'p-2.5 rounded-full',
    lg: 'p-3.5 rounded-full'
  };
  
  const iconSizes = {
    sm: 'w-3.5 h-3.5',
    md: 'w-5 h-5',
    lg: 'w-6 h-6'
  };
  
  // Handle changes to transcript
  useEffect(() => {
    if (transcript && onTranscriptChange) {
      onTranscriptChange(transcript);
    }
    
    if (isFinal && transcript && onTranscriptComplete) {
      onTranscriptComplete(transcript);
    }
  }, [transcript, isFinal, onTranscriptChange, onTranscriptComplete]);
  
  // Toggle listening
  const toggleListening = useCallback(() => {
    if (isListening) {
      stopListening();
    } else {
      setError(null);
      startListening({
        language: 'en-US',        continuous: false,
        interimResults: true
      }).catch((error: unknown) => {
        const errorMessage = error instanceof Error ? error.message : 'Could not start speech recognition';
        setError(errorMessage);
        console.error('Speech recognition error:', error);
      });
    }
  }, [isListening, stopListening, startListening]);
  
  // If speech recognition is not supported, return null or a disabled button
  if (!supportsSpeechRecognition) {
    return null; // Or a disabled button with tooltip explaining why it's disabled
  }
  
  return (
    <div className="flex items-center space-x-2">
      <button
        type="button"
        onClick={toggleListening}
        className={`${sizeClasses[size]} ${
          isListening 
            ? 'bg-red-500 hover:bg-red-600 text-white' 
            : 'bg-blue-500 hover:bg-blue-600 text-white'
        } transition-colors duration-200 ${className}`}
        aria-label={isListening ? 'Stop voice recording' : 'Start voice recording'}
        title={isListening ? 'Stop voice recording' : 'Start voice recording'}
      >
        {isListening ? (
          <FaMicrophoneSlash className={iconSizes[size]} />
        ) : (
          <FaMicrophone className={iconSizes[size]} />
        )}
      </button>
      
      {showTranscript && transcript && (
        <span className="text-sm text-gray-600 italic">
          {transcript}
        </span>
      )}
      
      {error && (
        <span className="text-xs text-red-500">
          {error}
        </span>
      )}
    </div>
  );
};

export default VoiceControlButton;
