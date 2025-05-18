import React, { useState } from 'react';

/**
 * AIAvatar - Component for displaying and animating the AI avatar
 * Handles emotions, lip sync, and voice interactions
 */
const AIAvatar: React.FC = () => {
  // Avatar state (emotion, speaking status)
  const [emotion, setEmotion] = useState<string>('neutral');
  const [isSpeaking, setIsSpeaking] = useState<boolean>(false);
  
  // Mock function to simulate different emotions
  const changeEmotion = (newEmotion: string) => {
    setEmotion(newEmotion);
  };
  
  // Mock function to simulate voice recording
  const startRecording = () => {
    console.log('Started voice recording...');
    // Voice recording logic will be implemented later
  };
  
  return (
    <div className="ai-avatar-container">
      <div className={`avatar ${emotion}`}>
        {/* Rive animation will be here */}
        <div className="placeholder-avatar">
          <p>AI Avatar ({emotion})</p>
          {isSpeaking && <p>Speaking...</p>}
        </div>
      </div>
      
      <div className="avatar-controls">
        <div className="emotion-debug">
          <p>Debug Controls:</p>
          <button onClick={() => changeEmotion('neutral')}>Neutral</button>
          <button onClick={() => changeEmotion('positive')}>Positive</button>
          <button onClick={() => changeEmotion('concerned')}>Concerned</button>
          <button onClick={() => changeEmotion('surprised')}>Surprised</button>
          <button onClick={() => changeEmotion('confused')}>Confused</button>
        </div>
        
        <div className="voice-controls">
          <button className="record-button" onClick={startRecording}>
            <span>🎤</span> Ask AI
          </button>
        </div>
      </div>
      
      <div className="feedback-area">
        <h3>AI Feedback</h3>
        <div className="feedback-messages">
          <p className="ai-message">I'm your AI coding companion. How can I help you today?</p>
        </div>
      </div>
    </div>
  );
};

export default AIAvatar;
