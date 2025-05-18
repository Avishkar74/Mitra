import React, { useState } from 'react';
import '../App.css';

/**
 * CompanionMode - Main component for the coding companion mode
 * Displays the question selection, code editor and AI avatar
 */
const CompanionMode: React.FC = () => {
  // State for the selected question, code, and AI feedback
  const [selectedQuestion, setSelectedQuestion] = useState<null | any>(null);
  const [userCode, setUserCode] = useState<string>('');
  const [feedback, setFeedback] = useState<string>('');

  return (
    <div className="companion-mode">
      <h1>Companion Mode</h1>
      <div className="companion-layout">
        <div className="question-panel">
          {/* Question selection will go here */}
          <h2>Select a Question</h2>
          <p>Choose from 15 questions (5 easy, 5 medium, 5 hard)</p>
        </div>
        <div className="editor-panel">
          {/* Monaco editor will go here */}
          <h2>Code Editor</h2>
          <p>Monaco editor will be integrated here</p>
        </div>
        <div className="ai-panel">
          {/* AI avatar will go here */}
          <h2>AI Companion</h2>
          <p>Rive animation and voice interaction will be here</p>
        </div>
      </div>
    </div>
  );
};

export default CompanionMode;
