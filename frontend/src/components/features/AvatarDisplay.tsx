import { memo, useState } from 'react';
import RiveAvatar from './RiveAvatar';
import AvatarPlaceholder from '../common/AvatarPlaceholder';
import type { CodingQuestion } from '../../types/questions';

interface AvatarDisplayProps {
  emotion: 'neutral' | 'positive' | 'concerned' | 'surprised' | 'confused';
  isSpeaking: boolean;
  selectedQuestion?: CodingQuestion | null;
  currentCode?: string;
  currentLanguage?: string;
}

/**
 * Memoized AvatarDisplay component - Displays the AI avatar with appropriate emotions
 * and status indicators. Optimized to prevent unnecessary re-renders.
 */
const AvatarDisplay = memo(({ 
  emotion, 
  isSpeaking, 
  selectedQuestion, 
  currentCode,
  currentLanguage 
}: AvatarDisplayProps) => {
  const [riveError, setRiveError] = useState<Error | null>(null);

  return (
    <div 
      className={`avatar-display flex-1 flex flex-col items-center justify-center mb-4 rounded-lg bg-gray-100 relative ${isSpeaking ? 'speaking' : ''}`}
      aria-live="polite"
      aria-atomic="true"
    >
      {/* Fallback to placeholder if Rive fails */}
      {riveError ? (
        <AvatarPlaceholder emotion={emotion} isSpeaking={isSpeaking} />
      ) : (
        <RiveAvatar emotion={emotion} isSpeaking={isSpeaking} onError={setRiveError} />
      )}
      
      {/* Status indicators */}
      {selectedQuestion && (
        <div className="absolute top-2 left-2 bg-blue-50 px-2 py-1 rounded-md text-xs text-blue-800">
          Helping with: {selectedQuestion.title}
        </div>
      )}
      
      {currentCode && currentCode.length > 0 && (
        <div className="absolute bottom-2 right-2 bg-green-50 px-2 py-1 rounded-md text-xs text-green-800">
          Analyzing {currentLanguage} code
        </div>
      )}
    </div>
  );
}, (prevProps: AvatarDisplayProps, nextProps: AvatarDisplayProps) => {
  // Custom comparison function for memoization
  // Only re-render if any of the displayed properties change
  if (prevProps.emotion !== nextProps.emotion || prevProps.isSpeaking !== nextProps.isSpeaking) {
    return false; // Re-render if avatar state changes
  }
  
  // Question title change
  if ((!prevProps.selectedQuestion && nextProps.selectedQuestion) || 
      (prevProps.selectedQuestion && !nextProps.selectedQuestion) ||
      (prevProps.selectedQuestion?.title !== nextProps.selectedQuestion?.title)) {
    return false;
  }
  
  // Code status changes (code presence or language change)
  const prevHasCode = prevProps.currentCode && prevProps.currentCode.length > 0;
  const nextHasCode = nextProps.currentCode && nextProps.currentCode.length > 0;
  if (prevHasCode !== nextHasCode || prevProps.currentLanguage !== nextProps.currentLanguage) {
    return false;
  }
  
  return true; // No re-render needed
});

export default AvatarDisplay;
