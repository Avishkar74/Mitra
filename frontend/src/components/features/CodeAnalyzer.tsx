import React, { useState } from 'react';
import type { AIFeedback } from '../../types/questions';
import { AIService } from '../../services/api';

interface CodeAnalyzerProps {
  code: string;
  language: string;
  questionId: number;
  onAnalysisComplete?: (feedback: AIFeedback) => void;
}

const CodeAnalyzer: React.FC<CodeAnalyzerProps> = ({
  code,
  language,
  questionId,
  onAnalysisComplete
}) => {
  const [feedback, setFeedback] = useState<AIFeedback | null>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const analyzeCode = async () => {
    setIsAnalyzing(true);
    setError(null);
    
    try {
      const result = await AIService.submitCodeForAnalysis(code, language, questionId);
      setFeedback(result);
      if (onAnalysisComplete) {
        onAnalysisComplete(result);
      }
    } catch (err) {
      setError('Failed to analyze code. Please try again.');
      console.error('Analysis error:', err);
    } finally {
      setIsAnalyzing(false);
    }
  };

  return (
    <div className="mt-6 bg-gray-50 rounded-lg p-4">
      <h3 className="text-lg font-medium mb-4">Code Analysis</h3>
      
      <button
        onClick={analyzeCode}
        disabled={isAnalyzing}
        className={`px-4 py-2 rounded-md ${
          isAnalyzing 
            ? 'bg-gray-400 cursor-not-allowed' 
            : 'bg-blue-600 hover:bg-blue-700 text-white'
        }`}
      >
        {isAnalyzing ? 'Analyzing...' : 'Analyze Code'}
      </button>
      
      {error && (
        <div className="mt-4 p-3 bg-red-100 text-red-700 rounded-md">
          {error}
        </div>
      )}
      
      {feedback && (
        <div className="mt-4">
          <div className={`p-4 rounded-md ${getFeedbackColorClass(feedback.type)}`}>
            <h4 className="font-semibold text-lg mb-2">{getFeedbackTypeLabel(feedback.type)}</h4>
            <p className="mb-3">{feedback.message}</p>
            
            {feedback.suggestion && (
              <div className="mt-2">
                <h5 className="font-medium">Suggestion:</h5>
                <p className="whitespace-pre-line">{feedback.suggestion}</p>
              </div>
            )}
            
            {feedback.codeIssues && feedback.codeIssues.length > 0 && (
              <div className="mt-4">
                <h5 className="font-medium mb-2">Specific Issues:</h5>
                <ul className="list-disc pl-5 space-y-2">
                  {feedback.codeIssues.map((issue, index) => (
                    <li key={index}>
                      {issue.lineNumber && <span className="font-mono">Line {issue.lineNumber}: </span>}
                      {issue.message}
                      {issue.suggestion && (
                        <p className="text-sm italic mt-1">Suggestion: {issue.suggestion}</p>
                      )}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

// Helper functions for UI rendering
const getFeedbackColorClass = (type: string): string => {
  switch (type) {
    case 'syntax':
      return 'bg-red-100 text-red-800';
    case 'logic':
      return 'bg-yellow-100 text-yellow-800';
    case 'efficiency':
      return 'bg-orange-100 text-orange-800';
    case 'bestPractice':
      return 'bg-blue-100 text-blue-800';
    case 'error':
      return 'bg-red-100 text-red-800';
    case 'general':
    default:
      return 'bg-green-100 text-green-800';
  }
};

const getFeedbackTypeLabel = (type: string): string => {
  switch (type) {
    case 'syntax':
      return 'Syntax Issues';
    case 'logic':
      return 'Logic Review';
    case 'efficiency':
      return 'Efficiency Analysis';
    case 'bestPractice':
      return 'Best Practices';
    case 'error':
      return 'Error';
    case 'general':
    default:
      return 'Analysis Result';
  }
};

export default CodeAnalyzer;
