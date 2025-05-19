import { memo, useState } from 'react';
import RiveAvatar from './RiveAvatar';
import AvatarPlaceholder from '../common/AvatarPlaceholder';
import type { AvatarEmotion, EyePosition } from '../../types/avatar';

interface AvatarDisplayProps {
  emotion: AvatarEmotion;
  isSpeaking: boolean;
  eyePosition?: EyePosition;
}

/**
 * Memoized AvatarDisplay component - Displays the AI avatar with appropriate emotions
 * and status indicators. Optimized to prevent unnecessary re-renders.
 */
const AvatarDisplay = memo(({ 
  emotion, 
  isSpeaking,
  eyePosition = { x: 0, y: 0 }
}: AvatarDisplayProps) => {
  const [riveError, setRiveError] = useState<Error | null>(null);

  return (
    <div 
      className={`avatar-display flex-1 flex flex-col items-center justify-center rounded-lg relative ${isSpeaking ? 'speaking' : ''} ${emotion === 'focused' ? 'focused' : ''}`}
      aria-live="polite"
      aria-atomic="true"
    >
      {/* Fallback to placeholder if Rive fails */}
      {riveError ? (
        <AvatarPlaceholder emotion={emotion} isSpeaking={isSpeaking} />
      ) : (
        <RiveAvatar 
          emotion={emotion} 
          isSpeaking={isSpeaking} 
          onError={setRiveError}
          eyePosition={eyePosition}
        />
      )}
      
      {/* Status indicators */}
      {emotion === 'focused' && (
        <div className="absolute top-2 left-2 bg-blue-100 px-2 py-1 rounded-md text-xs text-blue-800 animate-pulse">
          Focused on code
        </div>
      )}
      
      {isSpeaking && (
        <div className="absolute bottom-2 right-2 bg-green-100 px-2 py-1 rounded-md text-xs text-green-800 flex items-center space-x-1">
          <span className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></span>
          <span>Speaking</span>
        </div>
      )}
    </div>
  );
});

AvatarDisplay.displayName = 'AvatarDisplay';

export default AvatarDisplay;
