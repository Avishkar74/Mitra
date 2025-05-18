import React, { useState, useEffect, useCallback, useMemo } from 'react';
import AvatarDisplay from './AvatarDisplay';
import AIFeedback from './AIFeedback';
import type { CodingQuestion } from '../../types/questions';

/**
 * Props for the AIAvatar component
 * @typedef {Object} AIAvatarProps
 * @property {CodingQuestion | null} [selectedQuestion] - The currently selected coding question
 * @property {string} [currentCode] - The current code in the editor
 * @property {string} [currentLanguage] - The programming language of the current code
 */
interface AIAvatarProps {
  selectedQuestion?: CodingQuestion | null;
  currentCode?: string;
  currentLanguage?: string;
}

/**
 * Represents a feedback message from the AI or user
 * @typedef {Object} FeedbackMessage
 * @property {'ai' | 'user'} type - The type of message ('ai' or 'user')
 * @property {string} message - The content of the message
 * @property {number} timestamp - When the message was created
 * @property {string} [id] - Optional unique identifier for the message
 */
interface FeedbackMessage {
  type: 'ai' | 'user';
  message: string;
  timestamp: number;
  id?: string;
}

/**
 * An AI Avatar component that displays different emotions based on user interaction
 * and shows feedback messages to the user.
 */
const AIAvatar: React.FC<AIAvatarProps> = ({
  selectedQuestion,
  currentCode,
  currentLanguage = 'javascript'
}) => {
  // State for avatar's emotion and speech
  const [emotion, setEmotion] = useState<'neutral' | 'positive' | 'concerned' | 'surprised' | 'confused'>('neutral');
  const [isSpeaking, setIsSpeaking] = useState<boolean>(false);
  const [feedback, setFeedback] = useState<FeedbackMessage[]>(
    [
      { type: 'ai', message: "I'm your AI coding companion. How can I help you today?", timestamp: Date.now() }
    ]
  );
  const [isRecording, setIsRecording] = useState<boolean>(false);
  const [isThinking, setIsThinking] = useState<boolean>(false);
  const [questionAsked, setQuestionAsked] = useState<string>('');
  const [error, setError] = useState<string | null>(null);
  const [retryCount, setRetryCount] = useState<number>(0);
  const MAX_RETRIES = 3;
  
  // Memoize the feedback messages to prevent unnecessary re-renders
  const memoizedFeedback = useMemo(() => feedback, [feedback]);

  /**
   * Simulates the avatar speaking with proper animations and message display
   * @param message - The message to be spoken by the avatar
   * @param options - Optional configuration for the speech (speed, emotion)
   */
  const simulateSpeaking = useCallback((message: string, options?: { 
    speed?: 'slow' | 'normal' | 'fast',
    emotion?: 'neutral' | 'positive' | 'concerned' | 'surprised' | 'confused'
  }) => {
    try {
      // Input validation
      if (!message) {
        console.warn("Empty message passed to simulateSpeaking");
        return;
      }
      
      // Set speaking state and clear any previous errors
      setIsSpeaking(true);
      setError(null);
      
      // Set emotion if specified
      if (options?.emotion) {
        setEmotion(options.emotion);
      }
      
      // Create a unique ID for this message for tracking
      const messageId = `ai-msg-${Date.now()}-${Math.floor(Math.random() * 1000)}`;
      
      // Add message to feedback after a slight delay for natural conversation flow
      const feedbackTimer = setTimeout(() => {
        try {
          setFeedback(prev => [...prev, { 
            type: 'ai', 
            message, 
            timestamp: Date.now(),
            id: messageId
          }]);
        } catch (err) {
          console.error("Error adding feedback message:", err);
          setError("Failed to display AI response. Please try refreshing the page.");
        }
      }, 500);
      
      // Calculate speaking duration based on message length and optional speed setting
      const speedFactor = options?.speed === 'slow' ? 70 : 
                         options?.speed === 'fast' ? 30 : 50; // Default is 'normal' (50ms)
                         
      // Ensure minimum and maximum duration for natural feel
      const speakingDuration = Math.max(1000, Math.min(10000, message.length * speedFactor));
      
      // Stop speaking after the calculated duration
      const speakingTimer = setTimeout(() => {
        setIsSpeaking(false);
      }, speakingDuration);
      
      // Return cleanup function for timers
      return () => {
        clearTimeout(feedbackTimer);
        clearTimeout(speakingTimer);
      };
    } catch (error) {
      console.error("Error in simulateSpeaking:", error);
      setError("An error occurred while processing the speech. Please try again.");
      setIsSpeaking(false);
      return undefined;
    }
  }, []);

  // Function to update the avatar's emotion based on various factors
  const updateEmotion = useCallback(() => {
    if (!selectedQuestion) {
      setEmotion('neutral');
      return;
    }
    
    // Set emotion based on different conditions
    if (currentCode && currentCode.length > 100) {
      setEmotion('concerned'); // If there's a lot of code, look concerned
    } else if (selectedQuestion.difficulty === 'hard') {
      setEmotion('confused');  // Hard questions make the avatar confused
    } else {
      setEmotion('positive');  // Default to positive for other cases
    }
  }, [selectedQuestion, currentCode]);

  // Add feedback message from AI
  const addFeedback = useCallback((message: string) => {
    setFeedback(prev => [...prev, {
      type: 'ai', 
      message, 
      timestamp: Date.now(),
      id: `msg_${Date.now()}`
    }]);
  }, []);

  // Add user question to feedback
  const addUserQuestion = useCallback((message: string) => {
    setFeedback(prev => [...prev, {
      type: 'user', 
      message, 
      timestamp: Date.now(),
      id: `user_${Date.now()}`
    }]);
  }, []);

  // Clear feedback
  const clearFeedback = useCallback(() => {
    setFeedback([{
      type: 'ai',
      message: "I'm your AI coding companion. How can I help you today?",
      timestamp: Date.now()
    }]);
  }, []);
  
  // Handle question input change
  const handleQuestionChange = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    setQuestionAsked(e.target.value);
  }, []);
  
  // Handle form submission
  const handleQuestionSubmit = useCallback((e: React.FormEvent) => {
    e.preventDefault();
    if (!questionAsked.trim() || isThinking) return;
    
    // Add the user's question to the feedback
    addUserQuestion(questionAsked);
    
    // Set thinking state
    setIsThinking(true);
    
    // Simulate AI thinking
    setTimeout(() => {
      setIsThinking(false);
      
      // Generate an appropriate response
      let response = "I've analyzed your code and found some ways to improve it.";
      
      if (questionAsked.toLowerCase().includes('optimize')) {
        response = "To optimize this code, consider using memoization for expensive calculations and reducing unnecessary re-renders.";
      } else if (questionAsked.toLowerCase().includes('error')) {
        response = "I see the issue. There's a syntax error in your loop construction. Try adding proper brackets around your code block.";
      }
      
      // Simulate speaking
      simulateSpeaking(response, { emotion: 'positive' });
      
      // Clear the input
      setQuestionAsked('');
    }, 1500);
  }, [questionAsked, isThinking, addUserQuestion, simulateSpeaking]);
  
  // Toggle voice recording
  const toggleRecording = useCallback(() => {
    setIsRecording(prev => !prev);
    
    // If we're starting to record
    if (!isRecording) {
      // Simulate recording for 3 seconds then automatically stop
      setTimeout(() => {
        setIsRecording(false);
        // Pretend we captured a question
        const simulatedQuestions = [
          "How can I optimize this code?",
          "Why am I getting this error?",
          "What's a good approach to this problem?"
        ];
        const randomQuestion = simulatedQuestions[Math.floor(Math.random() * simulatedQuestions.length)];
        setQuestionAsked(randomQuestion);
        // Auto-submit after a short delay
        setTimeout(() => {
          addUserQuestion(randomQuestion);
          setIsThinking(true);
          
          setTimeout(() => {
            setIsThinking(false);
            simulateSpeaking("Based on my analysis, I recommend restructuring your loop to avoid the redundant calculations. This should improve performance significantly.",
              { emotion: 'positive' });
            setQuestionAsked('');
          }, 2000);
        }, 500);
      }, 3000);
    }
  }, [isRecording, addUserQuestion, simulateSpeaking]);
  
  // Update emotion when dependencies change
  useEffect(() => {
    updateEmotion();
  }, [updateEmotion, selectedQuestion, currentCode]);

  // Demo effect to simulate occasional AI proactive feedback
  useEffect(() => {
    let interval: ReturnType<typeof setInterval>;
    
    if (selectedQuestion && !isThinking && !isSpeaking) {
      // Simulate thinking and giving feedback occasionally
      interval = setInterval(() => {
        // Only give feedback 30% of the time
        if (Math.random() > 0.7) {
          const messages = [
            "That approach looks good!",
            "Consider optimizing this loop.",
            "Remember to handle edge cases.",
            "This algorithm has O(n²) complexity.",
            "You might want to add error handling here."
          ];
          
          simulateSpeaking(messages[Math.floor(Math.random() * messages.length)], {
            emotion: Math.random() > 0.5 ? 'positive' : 'concerned'
          });
        }
      }, 15000); // Every 15 seconds
    }
    
    return () => {
      if (interval) clearInterval(interval);
    };
  }, [selectedQuestion, simulateSpeaking, isThinking, isSpeaking]);

  /**
   * Resets error state and attempts recovery
   */
  const resetErrorState = useCallback(() => {
    setError(null);
    setRetryCount(0);
    setEmotion('neutral');
    
    // Add recovery message to feedback
    setFeedback(prev => [
      ...prev, 
      { 
        type: 'ai', 
        message: "I've reset my state. How can I help you now?", 
        timestamp: Date.now() 
      }
    ]);
  }, []);

  // Memoized avatar display component to prevent unnecessary re-renders
  const memoizedAvatarDisplay = useMemo(() => (
    <AvatarDisplay 
      emotion={emotion}
      isSpeaking={isSpeaking}
      selectedQuestion={selectedQuestion}
      currentCode={currentCode}
      currentLanguage={currentLanguage}
    />
  ), [emotion, isSpeaking, selectedQuestion, currentCode, currentLanguage]);

  return (
    <div className="ai-avatar bg-white shadow-lg rounded-xl p-4 h-full flex flex-col">
      <h2 className="text-xl font-bold mb-2 text-gray-800">Mitra AI Companion</h2>
      
      {/* Avatar Display */}
      {memoizedAvatarDisplay}
      
      {/* Error Messages */}
      {error && (
        <div className="error-message bg-red-100 text-red-700 p-2 rounded-md mb-3 text-sm">
          {error}
          <button 
            className="ml-2 text-red-500 hover:text-red-700" 
            onClick={() => setError(null)}
            aria-label="Dismiss error message"
          >
            ✕
          </button>
        </div>
      )}
      
      {/* AI Feedback Messages */}
      <AIFeedback 
        feedback={memoizedFeedback}
        isThinking={isThinking}
      />
      
      {/* Input area for asking questions */}
      <div className="user-interaction mt-auto">
        <div className="question-form mb-3">
          <form onSubmit={handleQuestionSubmit} className="flex gap-2">
            <input
              type="text"
              className="flex-1 px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-300"
              placeholder="Ask a question..."
              value={questionAsked}
              onChange={handleQuestionChange}
              disabled={isRecording || isThinking}
            />
            <button
              type="submit"
              className="px-3 py-2 bg-green-500 text-white rounded-lg hover:bg-green-600 transition"
              disabled={!questionAsked.trim() || isRecording || isThinking}
            >
              Ask
            </button>
          </form>
        </div>
        
        <div className="emotion-debug flex flex-wrap gap-2 mb-3">
          <button 
            className={`px-2 py-1 text-xs rounded ${emotion === 'neutral' ? 'bg-blue-500 text-white' : 'bg-gray-200'}`}
            onClick={() => setEmotion('neutral')}
          >
            Neutral
          </button>
          <button 
            className={`px-2 py-1 text-xs rounded ${emotion === 'positive' ? 'bg-green-500 text-white' : 'bg-gray-200'}`}
            onClick={() => setEmotion('positive')}
          >
            Positive
          </button>
          <button 
            className={`px-2 py-1 text-xs rounded ${emotion === 'concerned' ? 'bg-yellow-500 text-white' : 'bg-gray-200'}`}
            onClick={() => setEmotion('concerned')}
          >
            Concerned
          </button>
          <button 
            className={`px-2 py-1 text-xs rounded ${emotion === 'surprised' ? 'bg-purple-500 text-white' : 'bg-gray-200'}`}
            onClick={() => setEmotion('surprised')}
          >
            Surprised
          </button>
          <button 
            className={`px-2 py-1 text-xs rounded ${emotion === 'confused' ? 'bg-red-500 text-white' : 'bg-gray-200'}`}
            onClick={() => setEmotion('confused')}
          >
            Confused
          </button>
        </div>
        
        <div className="voice-controls">
          <button 
            className={`record-button w-full py-2 rounded-lg flex items-center justify-center gap-2 ${isRecording ? 'bg-red-500 text-white' : 'bg-blue-500 text-white'}`} 
            onClick={toggleRecording}
            disabled={isThinking}
          >
            <span>{isRecording ? '⏹️' : '🎤'}</span>
            {isRecording ? 'Stop Recording' : 'Voice Assistant'}
          </button>
        </div>
      </div>
    </div>
  );
};

export default AIAvatar;
