import { useEffect, useRef, useState, useImperativeHandle, forwardRef } from 'react';
import { useWebSpeech, type WebSpeechHook } from '../../hooks/useWebSpeech';
import { FaVolumeUp, FaVolumeMute, FaStop } from 'react-icons/fa';

interface VoiceFeedbackProps {
  /** The text to convert to speech */
  text?: string;
  /** Whether to automatically speak the text when it changes */
  autoSpeak?: boolean;
  /** Function called when speech synthesis starts */
  onSpeechStart?: () => void;
  /** Function called when speech synthesis ends */
  onSpeechEnd?: () => void;
  /** CSS class to apply to the button */
  className?: string;
  /** Button size variant */
  size?: 'sm' | 'md' | 'lg';
}

export interface VoiceFeedbackMethods {
  speak: (text?: string) => Promise<void>;
  stop: () => void;
  toggleMute: () => void;
  setAutoSpeak: (enabled: boolean) => void;
}

/**
 * Component that converts text to speech using Web Speech API
 */
const VoiceFeedback = forwardRef<VoiceFeedbackMethods, VoiceFeedbackProps>(
  (
    {
      text,
      autoSpeak = false,
      onSpeechStart,
      onSpeechEnd,
      className = '',
      size = 'md'
    },
    ref
  ) => {
    const {    speak: webSpeak,
    cancel,
    isSpeaking,
    supportsSpeechSynthesis,
    selectedVoice
    } = useWebSpeech();
    
    const [error, setError] = useState<string | null>(null);
    const [isMuted, setIsMuted] = useState(false);
    const [isAutoSpeakEnabled, setIsAutoSpeakEnabled] = useState(autoSpeak);
    const lastSpokenTextRef = useRef<string>('');
    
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
    
    // Expose methods through ref
    useImperativeHandle(ref, () => ({
      speak: async (textToSpeak?: string) => {
        await handleSpeak(textToSpeak ?? text);
      },
      stop: () => {
        handleStop();
      },
      toggleMute: () => {
        handleToggleMute();
      },
      setAutoSpeak: (enabled: boolean) => {
        setIsAutoSpeakEnabled(enabled);
      }
    }));
    
    // Speak text when it changes if autoSpeak is enabled
    useEffect(() => {
      // Only speak if:
      // 1. autoSpeak is enabled
      // 2. The text is provided and is different from the last spoken text
      // 3. Speech synthesis is supported
      // 4. Not currently muted
      // 5. Not currently speaking something else
      if (
        isAutoSpeakEnabled &&
        text &&
        text !== lastSpokenTextRef.current &&
        supportsSpeechSynthesis &&
        !isMuted &&
        !isSpeaking
      ) {
        lastSpokenTextRef.current = text;
        handleSpeak(text);
      }
    }, [text, isAutoSpeakEnabled, supportsSpeechSynthesis, isMuted, isSpeaking]);
    
    // Handle speak button click
    const handleSpeak = async (textToSpeak?: string) => {
      if (!textToSpeak) return;
      
      setError(null);
      
      if (onSpeechStart) {
        onSpeechStart();
      }
      
      try {
        await webSpeak(textToSpeak, {
          voice: selectedVoice,
          rate: 1,
          pitch: 1,
          volume: 1
        });
        
        if (onSpeechEnd) {
          onSpeechEnd();
        }
      } catch (error) {
        setError((error as Error).message || 'Could not synthesize speech');
        console.error('Speech synthesis error:', error);
        if (onSpeechEnd) {
          onSpeechEnd();
        }
      }
    };
    
    // Handle stop button click
    const handleStop = () => {
      cancel();
      if (onSpeechEnd) {
        onSpeechEnd();
      }
    };
    
    // Toggle mute
    const handleToggleMute = () => {
      setIsMuted(prev => {
        const newMuted = !prev;
        if (newMuted && isSpeaking) {
          cancel();
          if (onSpeechEnd) {
            onSpeechEnd();
          }
        }
        return newMuted;
      });
    };
    
    // If speech synthesis is not supported, return null
    if (!supportsSpeechSynthesis) {
      return null;
    }
    
    return (
      <div className="flex items-center space-x-2">
        {/* Toggle mute button */}
        <button
          type="button"
          onClick={handleToggleMute}
          className={`${sizeClasses[size]} bg-gray-200 hover:bg-gray-300 text-gray-700 transition-colors duration-200 ${className}`}
          aria-label={isMuted ? 'Enable voice feedback' : 'Disable voice feedback'}
          title={isMuted ? 'Enable voice feedback' : 'Disable voice feedback'}
        >
          {isMuted ? (
            <FaVolumeMute className={iconSizes[size]} />
          ) : (
            <FaVolumeUp className={iconSizes[size]} />
          )}
        </button>
        
        {/* Only show speak/stop button if not in auto mode or if currently speaking */}
        {(!isAutoSpeakEnabled || isSpeaking) && (
          <button
            type="button"
            onClick={() => (isSpeaking ? handleStop() : handleSpeak(text))}
            disabled={!text || isMuted}
            className={`${sizeClasses[size]} ${
              isSpeaking 
                ? 'bg-red-500 hover:bg-red-600 text-white' 
                : 'bg-blue-500 hover:bg-blue-600 text-white'
            } transition-colors duration-200 ${className} ${
              (!text || isMuted) ? 'opacity-50 cursor-not-allowed' : ''
            }`}
            aria-label={isSpeaking ? 'Stop speaking' : 'Speak text'}
            title={isSpeaking ? 'Stop speaking' : 'Speak text'}
          >
            {isSpeaking ? (
              <FaStop className={iconSizes[size]} />
            ) : (
              <FaVolumeUp className={iconSizes[size]} />
            )}
          </button>
        )}
        
        {error && (
          <span className="text-xs text-red-500">
            {error}
          </span>
        )}
      </div>
    );
  }
);

VoiceFeedback.displayName = 'VoiceFeedback';

export default VoiceFeedback;
