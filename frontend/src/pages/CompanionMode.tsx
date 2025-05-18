import React, { useState } from 'react';
import '../App.css';
import '../components/features/CompanionMode.css';
import QuestionBrowser from '../components/features/QuestionBrowser';
import QuestionDetail from '../components/features/QuestionDetail';
import CodeEditor from '../components/features/CodeEditor';
import AIAvatar from '../components/features/AIAvatar';
import { CodingQuestion } from '../types/questions';

/**
 * CompanionMode - Main component for the coding companion mode
 * Displays the question selection, code editor and AI avatar
 */
const CompanionMode: React.FC = () => {
  // State for the selected question, code, and view mode
  const [selectedQuestion, setSelectedQuestion] = useState<CodingQuestion | null>(null);
  const [viewMode, setViewMode] = useState<'browse' | 'detail'>('browse');
  
  // Handle question selection
  const handleSelectQuestion = (question: CodingQuestion) => {
    setSelectedQuestion(question);
    setViewMode('detail');
  };
  
  // Handle returning to question browser
  const handleBackToBrowse = () => {
    setViewMode('browse');
  };

  return (
    <div className="companion-mode py-6">
      <div className="container mx-auto px-4">
        <div className="companion-header mb-6">
          <h1 className="text-2xl font-bold text-gray-800">Companion Mode</h1>
          <p className="text-gray-600">Solve coding problems with AI assistance</p>
        </div>
        
        <div className="companion-layout grid grid-cols-1 md:grid-cols-12 gap-6">
          {/* Left panel: Questions */}
          <div className="question-panel md:col-span-3 space-y-4">
            {viewMode === 'browse' ? (
              <QuestionBrowser onQuestionSelect={handleSelectQuestion} />
            ) : (
              <div>
                <button 
                  onClick={handleBackToBrowse}
                  className="mb-4 flex items-center text-blue-600 hover:text-blue-800"
                >
                  <span className="mr-1">←</span> Back to questions
                </button>
                <QuestionDetail question={selectedQuestion} />
              </div>
            )}
          </div>
          
          {/* Middle panel: Code Editor */}
          <div className="editor-panel md:col-span-6">
            <CodeEditor />
          </div>
          
          {/* Right panel: AI Avatar */}
          <div className="ai-panel md:col-span-3">
            <AIAvatar />
          </div>
        </div>
      </div>
    </div>
  );
};

export default CompanionMode;
