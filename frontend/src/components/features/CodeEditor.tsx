import React, { useState } from 'react';

/**
 * CodeEditor - Component for the Monaco code editor
 * Handles language selection and code editing
 */
const CodeEditor: React.FC = () => {
  const [language, setLanguage] = useState<string>('javascript');
  const [code, setCode] = useState<string>('// Write your code here');
  
  // Languages supported in the editor
  const supportedLanguages = [
    { id: 'javascript', name: 'JavaScript' },
    { id: 'python', name: 'Python' },
    { id: 'cpp', name: 'C++' },
    { id: 'java', name: 'Java' },
  ];

  return (
    <div className="code-editor-container">
      <div className="language-selector">
        {supportedLanguages.map(lang => (
          <button 
            key={lang.id}
            className={language === lang.id ? 'active' : ''} 
            onClick={() => setLanguage(lang.id)}
          >
            {lang.name}
          </button>
        ))}
      </div>
      
      <div className="monaco-container">
        {/* Monaco editor will be integrated here */}
        <textarea 
          className="placeholder-editor"
          value={code}
          onChange={(e) => setCode(e.target.value)}
          placeholder="Write your code here"
        />
      </div>
      
      <div className="editor-actions">
        <button className="run-button">Run Code</button>
        <button className="submit-button">Submit Solution</button>
        <button className="reset-button">Reset</button>
      </div>
    </div>
  );
};

export default CodeEditor;
