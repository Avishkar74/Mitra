import React, { useState, useRef, useEffect } from 'react';
import Editor from '@monaco-editor/react';
import type { CodingQuestion } from '../../types/questions';

interface CodeEditorProps {
  selectedQuestion?: CodingQuestion | null;
  onCodeChange?: (code: string) => void;
  onLanguageChange?: (language: 'javascript' | 'python' | 'cpp' | 'java') => void;
}

/**
 * CodeEditor - Component for the Monaco code editor
 * Handles language selection and code editing
 */
const CodeEditor: React.FC<CodeEditorProps> = ({ 
  selectedQuestion, 
  onCodeChange, 
  onLanguageChange 
}) => {
  const [language, setLanguage] = useState<'javascript' | 'python' | 'cpp' | 'java'>('javascript');
  const [code, setCode] = useState<string>('// Write your code here');
  const [isRunning, setIsRunning] = useState<boolean>(false);
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false);
  const editorRef = useRef<any>(null);
  
  // Languages supported in the editor with their Monaco identifiers
  const supportedLanguages = [
    { id: 'javascript' as const, name: 'JavaScript', monacoId: 'javascript' },
    { id: 'python' as const, name: 'Python', monacoId: 'python' },
    { id: 'cpp' as const, name: 'C++', monacoId: 'cpp' },
    { id: 'java' as const, name: 'Java', monacoId: 'java' },
  ];

  // Default code snippets for each language
  const defaultCodeSnippets = {
    javascript: '// JavaScript solution\nfunction solve(input) {\n  // Your code here\n  return result;\n}',
    python: '# Python solution\ndef solve(input):\n    # Your code here\n    return result',
    cpp: '// C++ solution\n#include <iostream>\n\nint solve(int input) {\n    // Your code here\n    return result;\n}',
    java: '// Java solution\nclass Solution {\n    public int solve(int input) {\n        // Your code here\n        return result;\n    }\n}'
  };
    // Effect to update code when question changes
  useEffect(() => {
    if (selectedQuestion && selectedQuestion.solutionTemplate) {
      // Load the template for the current language when a question is selected
      const newCode = selectedQuestion.solutionTemplate[language];
      setCode(newCode);
      
      // Notify parent component of code change
      if (onCodeChange) {
        onCodeChange(newCode);
      }
    }
  }, [selectedQuestion, language, onCodeChange]);
  
  // Handle editor mount
  const handleEditorDidMount = (editor: any) => {
    editorRef.current = editor;
  };

  // Handle language change
  const handleLanguageChange = (newLanguage: 'javascript' | 'python' | 'cpp' | 'java') => {
    setLanguage(newLanguage);
    
    // If we have a selected question, use its template
    if (selectedQuestion && selectedQuestion.solutionTemplate) {
      const newCode = selectedQuestion.solutionTemplate[newLanguage];
      setCode(newCode);
      if (onCodeChange) {
        onCodeChange(newCode);
      }
    } else {
      // Otherwise use the default template
      const newCode = defaultCodeSnippets[newLanguage];
      setCode(newCode);
      if (onCodeChange) {
        onCodeChange(newCode);
      }
    }
    
    // Notify parent component of language change
    if (onLanguageChange) {
      onLanguageChange(newLanguage);
    }
  };
  
  // Run code (will be implemented with backend integration later)
  const runCode = () => {
    setIsRunning(true);
    console.log(`Running ${language} code:`, code);
    
    // Simulate API call with delay
    setTimeout(() => {
      setIsRunning(false);
      // This will be replaced with actual execution later
      alert('Code execution will be implemented in a future phase.');
    }, 1500);
  };
    // Submit solution for AI analysis and test case validation
  const submitSolution = () => {
    setIsSubmitting(true);
    
    // The actual analysis and validation will be handled by the parent component
    if (selectedQuestion) {
      // Just notify the parent that a submission is happening
      if (onCodeChange) {
        // Trigger the parent's handler with current code to initiate analysis
        onCodeChange(code);
      }
      
      // Set a timeout to reset the submitting state
      setTimeout(() => {
        setIsSubmitting(false);
      }, 500);
    } else {
      setIsSubmitting(false);
      alert('Please select a question first.');
    }
  };
    // Reset code to default for current language
  const resetCode = () => {
    let newCode: string;
    
    if (selectedQuestion && selectedQuestion.solutionTemplate) {
      newCode = selectedQuestion.solutionTemplate[language];
      setCode(newCode);
    } else {
      newCode = defaultCodeSnippets[language];
      setCode(newCode);
    }
    
    // Notify parent component of code change
    if (onCodeChange) {
      onCodeChange(newCode);
    }
  };

  return (
    <div className="code-editor-container">
      <div className="language-selector">
        {supportedLanguages.map(lang => (
          <button 
            key={lang.id}
            className={`lang-btn ${language === lang.id ? 'active' : ''}`}
            onClick={() => handleLanguageChange(lang.id)}
          >
            {lang.name}
          </button>
        ))}
      </div>
      
      {selectedQuestion && (
        <div className="selected-question-info px-3 py-2 bg-blue-50 border-b border-blue-200">
          <p className="font-medium text-blue-800">
            {selectedQuestion.title} 
            <span className={`ml-2 px-2 py-0.5 text-xs rounded-full ${
              selectedQuestion.difficulty === 'easy' ? 'bg-green-100 text-green-800' : 
              selectedQuestion.difficulty === 'medium' ? 'bg-yellow-100 text-yellow-800' : 
              'bg-red-100 text-red-800'
            }`}>
              {selectedQuestion.difficulty}
            </span>
          </p>
        </div>
      )}
      
      <div className="monaco-container">
        <Editor
          height="60vh"
          language={supportedLanguages.find(l => l.id === language)?.monacoId}
          value={code}
          onChange={(value) => {
            const newValue = value || '';
            setCode(newValue);
            if (onCodeChange) {
              onCodeChange(newValue);
            }
          }}
          onMount={handleEditorDidMount}
          theme="vs-dark"
          options={{
            minimap: { enabled: true },
            fontSize: 14,
            scrollBeyondLastLine: false,
            automaticLayout: true,
            tabSize: 2,
            renderLineHighlight: 'all',
            wordWrap: 'on'
          }}
        />
      </div>
      
      <div className="editor-actions">
        <button 
          className="run-button flex items-center" 
          onClick={runCode}
          disabled={isRunning || isSubmitting}
        >
          {isRunning ? (
            <>
              <span className="inline-block animate-spin rounded-full h-4 w-4 border-t-2 border-b-2 border-white mr-2"></span>
              Running...
            </>
          ) : 'Run Code'}
        </button>
        
        <button 
          className="submit-button flex items-center" 
          onClick={submitSolution}
          disabled={isRunning || isSubmitting}
        >
          {isSubmitting ? (
            <>
              <span className="inline-block animate-spin rounded-full h-4 w-4 border-t-2 border-b-2 border-white mr-2"></span>
              Submitting...
            </>
          ) : 'Submit Solution'}
        </button>
        
        <button 
          className="reset-button" 
          onClick={resetCode}
          disabled={isRunning || isSubmitting}
        >
          Reset
        </button>
      </div>
    </div>
  );
};

export default CodeEditor;
