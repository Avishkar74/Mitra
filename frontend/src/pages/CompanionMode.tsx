import React, { useState, useCallback, useMemo } from 'react';
import '../App.css';
import '../components/features/CompanionMode.css';
import QuestionBrowser from '../components/features/QuestionBrowser';
import QuestionDetail from '../components/features/QuestionDetail';
import CodeEditor from '../components/features/CodeEditor';
import AIAvatar from '../components/features/AIAvatar';
import CodeAnalyzer from '../components/features/CodeAnalyzer';
import TestCaseValidator from '../components/features/TestCaseValidator';
import ErrorBoundary from '../components/common/ErrorBoundary';
import type { CodingQuestion, AIFeedback, TestValidationResult } from '../types/questions';

/**
 * CompanionMode - Main component for the coding companion mode
 * Displays the question selection, code editor and AI avatar
 */
const CompanionMode: React.FC = () => {
  // State for the selected question, code, view mode, and code editing
  const [selectedQuestion, setSelectedQuestion] = useState<CodingQuestion | null>(null);
  const [viewMode, setViewMode] = useState<'browse' | 'detail'>('browse');
  const [currentCode, setCurrentCode] = useState<string>('// Write your code here');
  const [currentLanguage, setCurrentLanguage] = useState<'javascript' | 'python' | 'cpp' | 'java'>('javascript');
  const [showAnalysis, setShowAnalysis] = useState<boolean>(false);
  const [showTestValidation, setShowTestValidation] = useState<boolean>(false);
  const [aiFeedback, setAiFeedback] = useState<AIFeedback | null>(null);
  const [testResults, setTestResults] = useState<TestValidationResult | null>(null);

  // Handle question selection - memoized to prevent unnecessary re-renders
  const handleSelectQuestion = useCallback((question: CodingQuestion) => {
    setSelectedQuestion(question);
    setViewMode('detail');
  }, []);
  
  // Handle returning to question browser - memoized
  const handleBackToBrowse = useCallback(() => {
    setViewMode('browse');
  }, []);
  // Handle code changes from the editor - memoized
  const handleCodeChange = useCallback((code: string) => {
    setCurrentCode(code);
    
    // Reset analysis and test validation when code changes
    if (showAnalysis || showTestValidation) {
      setShowAnalysis(false);
      setShowTestValidation(false);
    }
  }, [showAnalysis, showTestValidation]);

  // Handle language changes from the editor - memoized
  const handleLanguageChange = useCallback((language: 'javascript' | 'python' | 'cpp' | 'java') => {
    setCurrentLanguage(language);
    
    // Reset analysis and test validation when language changes
    if (showAnalysis || showTestValidation) {
      setShowAnalysis(false);
      setShowTestValidation(false);
    }
  }, [showAnalysis, showTestValidation]);
    // Handle code submission for AI analysis
  const handleCodeSubmission = useCallback(() => {
    if (selectedQuestion && currentCode) {
      setShowAnalysis(true);
      setShowTestValidation(true);
      // Update AI feedback and reset test results when submitting new code
      setAiFeedback(null);
      setTestResults(null);
    }
  }, [selectedQuestion, currentCode]);
  
  // Handle AI analysis completion
  const handleAnalysisComplete = useCallback((feedback: AIFeedback) => {
    setAiFeedback(feedback);
  }, []);
  
  // Handle test validation completion
  const handleValidationComplete = useCallback((results: TestValidationResult) => {
    setTestResults(results);
  }, []);
  // Handle errors in components - memoized
  const handleComponentError = useCallback((error: Error, errorInfo: React.ErrorInfo) => {
    console.error("Component error:", error, errorInfo);
    // Here you could send error to a logging service
  }, []);
  
  // Memoize error fallback component to prevent recreation on each render
  const errorFallback = useMemo(() => (
    <div className="p-4 bg-red-50 border border-red-200 rounded-lg">
      <h3 className="text-lg font-semibold text-red-800 mb-2">Failed to load questions</h3>
      <p className="mb-4">Sorry, we encountered an error loading the question browser.</p>
      <button 
        onClick={() => window.location.reload()}
        className="px-4 py-2 bg-red-600 text-white rounded-md hover:bg-red-700"
      >
        Reload page
      </button>
    </div>
  ), []);
  return (
    <div className="companion-mode py-6">
      <div className="container mx-auto px-4">
        <div className="companion-header mb-6">
          <h1 className="text-2xl font-bold text-gray-800">Companion Mode</h1>
          <p className="text-gray-600">Solve coding problems with AI assistance</p>
          {selectedQuestion && (
            <button
              onClick={handleCodeSubmission}
              className="mt-4 px-4 py-2 bg-blue-500 text-white rounded-md hover:bg-blue-600 transition-colors"
              disabled={!currentCode}
            >
              {showAnalysis ? 'Analyzing Code...' : 'Analyze Code'}
            </button>
          )}
        </div>
        
        <div className="companion-layout grid grid-cols-1 md:grid-cols-12 gap-6">
          {/* Left panel: Questions */}          <div className="question-panel md:col-span-3 space-y-4">
            <ErrorBoundary 
              onError={handleComponentError}
              fallback={errorFallback}
            >              {useMemo(() => {
                return viewMode === 'browse' ? (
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
                );
              }, [viewMode, handleSelectQuestion, handleBackToBrowse, selectedQuestion])}
            </ErrorBoundary>
          </div>          {/* Middle panel: Code Editor */}
          <div className="editor-panel md:col-span-6">
            <ErrorBoundary onError={handleComponentError}>
              {useMemo(() => (
                <>
                  <CodeEditor 
                    selectedQuestion={selectedQuestion} 
                    onCodeChange={handleCodeChange}
                    onLanguageChange={handleLanguageChange}
                  />
                  
                  {selectedQuestion && showAnalysis && (
                    <div className="mt-4">
                      <CodeAnalyzer 
                        code={currentCode}
                        language={currentLanguage}
                        questionId={selectedQuestion.id}
                        onAnalysisComplete={handleAnalysisComplete}
                      />
                      
                      {aiFeedback && (
                        <div className="mt-4 p-4 bg-blue-50 rounded-lg">
                          <h3 className="font-semibold text-blue-800">AI Analysis</h3>
                          <div className="mt-2 text-blue-700">{aiFeedback.message}</div>
                        </div>
                      )}
                    </div>
                  )}
                  
                  {selectedQuestion && showTestValidation && (
                    <div className="mt-4">
                      <TestCaseValidator
                        code={currentCode}
                        language={currentLanguage}
                        questionId={selectedQuestion.id}
                        onValidationComplete={handleValidationComplete}
                      />
                      
                      {testResults && (
                        <div className={`mt-4 p-4 rounded-lg ${testResults.passed ? 'bg-green-50' : 'bg-red-50'}`}>
                          <h3 className={`font-semibold ${testResults.passed ? 'text-green-800' : 'text-red-800'}`}>
                            Test Results
                          </h3>
                          <div className={`mt-2 ${testResults.passed ? 'text-green-700' : 'text-red-700'}`}>
                            {testResults.message}
                          </div>
                        </div>
                      )}
                    </div>
                  )}
                </>
              ), [selectedQuestion, handleCodeChange, handleLanguageChange, showAnalysis, 
                  showTestValidation, currentCode, currentLanguage, handleAnalysisComplete, 
                  handleValidationComplete, aiFeedback, testResults])}
            </ErrorBoundary>
          </div>
          
          {/* Right panel: AI Avatar */}
          <div className="ai-panel md:col-span-3">
            <ErrorBoundary onError={handleComponentError}>
              {useMemo(() => (
                <AIAvatar 
                  selectedQuestion={selectedQuestion}
                  currentCode={currentCode}
                  currentLanguage={currentLanguage}
                />
              ), [selectedQuestion, currentCode, currentLanguage])}
            </ErrorBoundary>
          </div>
        </div>
      </div>
    </div>
  );
};

export default CompanionMode;
