import React, { useEffect, useRef, useState } from 'react';
import { useRive, Layout, Fit, Alignment } from '@rive-app/react-canvas';
import type { RiveRef } from '@rive-app/react-canvas/dist/types/types';
import './RiveAvatar.css';

interface RiveAvatarProps {
  emotion: 'neutral' | 'positive' | 'concerned' | 'surprised' | 'confused';
  isSpeaking: boolean;
  width?: number;
  height?: number;
  onError?: (error: Error) => void;
}

/**
 * RiveAvatar component - Displays an animated avatar using Rive animations
 * The avatar changes expressions based on emotion and has speaking animations
 */
const RiveAvatar: React.FC<RiveAvatarProps> = ({
  emotion,
  isSpeaking,
  width = 300,
  height = 300,
  onError
}) => {
  const [isLoading, setIsLoading] = useState(true);
  const [loadError, setLoadError] = useState<Error | null>(null);
  
  const { rive: riveInstance, RiveComponent } = useRive({
    src: '/animations/avatar.riv',
    stateMachines: ['State Machine 1'],
    artboard: 'Avatar',
    layout: new Layout({
      fit: Fit.Contain,
      alignment: Alignment.Center,
    }),
    autoplay: true,    onLoadError: (e: Event | Error) => {
      const error = e instanceof Error ? e : new Error('Failed to load Rive animation');
      console.error('Error loading Rive animation:', error);
      setLoadError(error);
      setIsLoading(false);
      onError?.(error);
    }
  });

  const previousEmotion = useRef(emotion);
  const previousSpeaking = useRef(isSpeaking);

  useEffect(() => {
    if (!riveInstance) return;

    try {
      // Update emotion state if it changed
      if (previousEmotion.current !== emotion) {
        const emotionInput = riveInstance.stateMachineInputs('State Machine 1')
          .find(input => input.name === 'Emotion');
        
        if (emotionInput) {
          // Map our emotion states to animation numbers
          const emotionMap = {
            neutral: 0,
            positive: 1,
            concerned: 2,
            surprised: 3,
            confused: 4
          };
          
          emotionInput.value = emotionMap[emotion];
          previousEmotion.current = emotion;
        }
      }

      // Update speaking state if it changed
      if (previousSpeaking.current !== isSpeaking) {
        const speakingInput = riveInstance.stateMachineInputs('State Machine 1')
          .find(input => input.name === 'isSpeaking');
        
        if (speakingInput) {
          speakingInput.value = isSpeaking;
          previousSpeaking.current = isSpeaking;
        }
      }
    } catch (error) {
      console.error('Error updating Rive animation state:', error);
      if (error instanceof Error) {
        onError?.(error);
      }
    }
  }, [riveInstance, emotion, isSpeaking, onError]);

  // Set loading state when Rive instance is ready
  useEffect(() => {
    if (riveInstance) {
      setIsLoading(false);
    }
  }, [riveInstance]);

  return (
    <div 
      style={{ width, height }}
      className="rive-avatar-container relative"
      role="img"
      data-emotion={emotion}
      data-speaking={isSpeaking}
      aria-label={`AI avatar showing ${emotion} emotion${isSpeaking ? ' and speaking' : ''}`}
    >
      <RiveComponent />
      
      {/* Loading state overlay */}
      {isLoading && (
        <div className="absolute inset-0 flex items-center justify-center bg-gray-100 bg-opacity-75">
          <div className="animate-spin rounded-full h-8 w-8 border-t-2 border-b-2 border-blue-500"></div>
        </div>
      )}
      
      {/* Error state overlay */}
      {loadError && (
        <div className="absolute inset-0 flex items-center justify-center bg-red-50 bg-opacity-75">
          <div className="text-center p-4">
            <span className="text-red-600 text-sm">Failed to load avatar</span>
            <button 
              onClick={() => window.location.reload()}
              className="block mt-2 text-xs text-blue-600 hover:underline"
            >
              Retry
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default React.memo(RiveAvatar);
