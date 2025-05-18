import React from 'react';

interface AvatarPlaceholderProps {
  emotion: 'neutral' | 'positive' | 'concerned' | 'surprised' | 'confused';
  isSpeaking: boolean;
}

/**
 * AvatarPlaceholder - Temporary component until we integrate Rive animations
 * Shows a placeholder based on emotion and speaking states
 */
const AvatarPlaceholder: React.FC<AvatarPlaceholderProps> = ({ emotion, isSpeaking }) => {
  // Map emotions to emoji representations
  const emotionEmojis = {
    neutral: '😐',
    positive: '😊',
    concerned: '🤔',
    surprised: '😮',
    confused: '😕'
  };

  // Add speaking indicator to emoji if speaking
  const displayEmoji = isSpeaking ? `${emotionEmojis[emotion]}💬` : emotionEmojis[emotion];
  
  return (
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
  );
};

export default AvatarPlaceholder;
