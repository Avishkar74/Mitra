import React, { useState, useRef } from 'react';
import Editor from '@monaco-editor/react';

/**
 * CodeEditor - Component for the Monaco code editor
 * Handles language selection and code editing
 */
const CodeEditor: React.FC = () => {
  const [language, setLanguage] = useState<string>('javascript');
  const [code, setCode] = useState<string>('// Write your code here');
  const editorRef = useRef<any>(null);
  
  // Languages supported in the editor with their Monaco identifiers
  const supportedLanguages = [
    { id: 'javascript', name: 'JavaScript', monacoId: 'javascript' },
    { id: 'python', name: 'Python', monacoId: 'python' },
    { id: 'cpp', name: 'C++', monacoId: 'cpp' },
    { id: 'java', name: 'Java', monacoId: 'java' },
  ];

  // Default code snippets for each language
  const defaultCodeSnippets: Record<string, string> = {
    javascript: '// JavaScript solution\nfunction solve(input) {\n  // Your code here\n  return result;\n}',
    python: '# Python solution\ndef solve(input):\n    # Your code here\n    return result',
    cpp: '// C++ solution\n#include <iostream>\n\nint solve(int input) {\n    // Your code here\n    return result;\n}',
    java: '// Java solution\nclass Solution {\n    public int solve(int input) {\n        // Your code here\n        return result;\n    }\n}'
  };
  
  // Handle editor mount
  const handleEditorDidMount = (editor: any) => {
    editorRef.current = editor;
  };

  // Handle language change
  const handleLanguageChange = (newLanguage: string) => {
    setLanguage(newLanguage);
    setCode(defaultCodeSnippets[newLanguage]);
  };
  
  // Run code (will be implemented with backend integration later)
  const runCode = () => {
    console.log(`Running ${language} code:`, code);
    // This will be replaced with actual execution later
    alert('Code execution will be implemented in a future phase.');
  };
  
  // Submit solution (will be implemented with AI integration later)
  const submitSolution = () => {
    console.log(`Submitting ${language} solution:`, code);
    // This will be replaced with actual submission later
    alert('Solution submission will be implemented in a future phase.');
  };
  
  // Reset code to default for current language
  const resetCode = () => {
    setCode(defaultCodeSnippets[language]);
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
      
      <div className="monaco-container">
        <Editor
          height="60vh"
          language={supportedLanguages.find(l => l.id === language)?.monacoId}
          value={code}
          onChange={(value) => setCode(value || '')}
          onMount={handleEditorDidMount}
          theme="vs-dark"
          options={{
            minimap: { enabled: true },
            fontSize: 14,
            scrollBeyondLastLine: false,
            automaticLayout: true,
            tabSize: 2,
            renderLineHighlight: 'all'
          }}
        />
      </div>
      
      <div className="editor-actions">
        <button className="run-button" onClick={runCode}>Run Code</button>
        <button className="submit-button" onClick={submitSolution}>Submit Solution</button>
        <button className="reset-button" onClick={resetCode}>Reset</button>
      </div>
    </div>
  );
};

export default CodeEditor;
