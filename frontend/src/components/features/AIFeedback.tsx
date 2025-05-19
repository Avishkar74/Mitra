import { memo } from 'react';

interface FeedbackMessage {
  type: 'ai' | 'user';
  message: string;
  timestamp: number;
  id?: string;
}

interface AIFeedbackProps {
  feedback: FeedbackMessage[];
  isThinking: boolean;
}

/**
 * AIFeedback component - Displays AI and user messages in a conversation format
 * Memoized to prevent unnecessary re-renders
 */
const AIFeedback = memo(({ feedback, isThinking }: AIFeedbackProps) => {
  return (
    <div 
      className="feedback-messages space-y-3" 
      aria-live="polite"
      aria-relevant="additions"
      role="log"
      aria-label="Conversation history"
    >
      {feedback.map((item, index) => (
        <div 
          key={item.id || item.timestamp || index} 
          className={`message p-2 rounded-lg ${item.type === 'ai' ? 'bg-blue-100 ml-2' : 'bg-gray-100 mr-2 text-right'}`}
          role={item.type === 'ai' ? 'status' : ''}
        >
          <p className="text-sm">
            <span className="sr-only">{item.type === 'ai' ? 'AI says: ' : 'You asked: '}</span>
            {item.message}
          </p>
          {item.timestamp && (
            <span className="text-xs text-gray-500 block mt-1" aria-hidden="true">
              {new Date(item.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
            </span>
          )}
        </div>
      ))}
        {isThinking && (
        <div 
          className="message p-2 rounded-lg bg-blue-100 ml-2"
          role="status"
          aria-label="AI is thinking"
          data-testid="thinking-indicator"
        >
          <div className="flex items-center space-x-1">
            <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce"></div>
            <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce delay-150"></div>
            <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce delay-300"></div>
            <span className="text-xs text-blue-600 ml-2">Thinking...</span>
          </div>
        </div>
      )}
    </div>
  );
}, (prevProps: AIFeedbackProps, nextProps: AIFeedbackProps) => {
  // Custom comparison function to optimize re-renders
  // Only re-render if the feedback length changes or thinking state changes
  // This prevents re-renders when parent component renders for unrelated reasons
  if (prevProps.isThinking !== nextProps.isThinking) {
    return false; // Re-render if thinking state changes
  }
  
  if (prevProps.feedback.length !== nextProps.feedback.length) {
    return false; // Re-render if new messages are added
  }
  
  // Check if the latest message content is the same (prevent re-renders when timestamps are updated)
  if (prevProps.feedback.length > 0 && nextProps.feedback.length > 0) {
    const prevLatest = prevProps.feedback[prevProps.feedback.length - 1];
    const nextLatest = nextProps.feedback[nextProps.feedback.length - 1];
    if (prevLatest.message !== nextLatest.message || prevLatest.type !== nextLatest.type) {
      return false; // Re-render if the latest message changed
    }
  }
  
  return true; // Don't re-render otherwise
});

export default AIFeedback;
