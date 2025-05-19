import React, { useMemo } from 'react';
import type { AvatarEmotion } from '../../types/avatar';

interface AvatarPlaceholderProps {
  emotion: AvatarEmotion;
  isSpeaking: boolean;
}

/**
 * AvatarPlaceholder - Temporary component until we integrate Rive animations
 * Shows a placeholder based on emotion and speaking states
 * Wrapped in React.memo to prevent unnecessary re-renders
 */
const AvatarPlaceholder: React.FC<AvatarPlaceholderProps> = React.memo(({ emotion, isSpeaking }) => {
  // Map emotions to emoji representations
  const emotionEmojis: Record<AvatarEmotion, string> = {
    neutral: '😐',
    positive: '😊',
    concerned: '🤔',
    surprised: '😮',
    confused: '😕',
    focused: '🤔'
  };

  // Add speaking indicator to emoji if speaking
  const displayEmoji = isSpeaking ? `${emotionEmojis[emotion]}💬` : emotionEmojis[emotion];
    // Memoize the avatar display to prevent unnecessary re-renders
  const avatarContent = useMemo(() => (
    <div className="avatar-placeholder flex flex-col items-center justify-center">
      <div className="emoji text-7xl mb-2">{displayEmoji}</div>
      <div className="status-text text-sm font-medium">
        {emotion.charAt(0).toUpperCase() + emotion.slice(1)}
        {isSpeaking && <span className="ml-2">(Speaking...)</span>}
      </div>
      {isSpeaking && (
        <div className="speaking-indicator flex gap-1 mt-2">
          <div className="w-2 h-2 bg-blue-500 rounded-full animate-pulse"></div>
          <div className="w-2 h-2 bg-blue-500 rounded-full animate-pulse delay-100"></div>
          <div className="w-2 h-2 bg-blue-500 rounded-full animate-pulse delay-200"></div>
        </div>
      )}
    </div>
  ), [emotion, isSpeaking, displayEmoji]);
  
  return avatarContent;
}, (prevProps, nextProps) => {
  // Custom comparison function to prevent unnecessary re-renders
  // Only re-render if emotion or speaking state has changed
  return prevProps.emotion === nextProps.emotion && 
         prevProps.isSpeaking === nextProps.isSpeaking;
});

export default AvatarPlaceholder;
