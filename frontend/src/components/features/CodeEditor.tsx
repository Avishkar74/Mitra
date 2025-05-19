import React, { useState, useRef, useEffect, useCallback } from 'react';
import  type { OnMount, OnChange } from '@monaco-editor/react';
import Editor from '@monaco-editor/react';
import type { editor } from 'monaco-editor';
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
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const editorRef = useRef<editor.IStandaloneCodeEditor | null>(null);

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

  // Theme configuration
  const editorTheme = {
    colors: {
      'editor.background': '#1e1e1e',
      'editor.foreground': '#d4d4d4',
      'editor.lineHighlightBackground': '#2c2c2c',
      'editorLineNumber.foreground': '#858585',
      'editor.selectionBackground': '#264f78',
      'editor.inactiveSelectionBackground': '#3a3d41'
    }
  };

  // Handle editor mount
  const handleEditorDidMount: OnMount = useCallback((editor, monaco) => {
    editorRef.current = editor;
    setIsLoading(false);

    // Define custom theme
    monaco.editor.defineTheme('mitraTheme', {
      base: 'vs-dark',
      inherit: true,
      rules: [],
      colors: editorTheme.colors
    });

    // Set the theme
    monaco.editor.setTheme('mitraTheme');

    // Configure editor
    editor.updateOptions({
      minimap: { enabled: false },
      fontSize: 14,
      lineNumbers: 'on',
      renderWhitespace: 'all',
      tabSize: 2,
      scrollBeyondLastLine: false,
      automaticLayout: true,
      wordWrap: 'on',
      snippetSuggestions: 'top',
      suggestOnTriggerCharacters: true,
      acceptSuggestionOnEnter: 'on',
      cursorBlinking: 'smooth',
      cursorSmoothCaretAnimation: 'on'
    });

    // Add custom keybindings
    editor.addCommand(monaco.KeyMod.CtrlCmd | monaco.KeyCode.KeyS, () => {
      // Save functionality can be added here
      console.log('Save command triggered');
    });
  }, []);

  // Handle code changes
  const handleEditorChange: OnChange = useCallback((value) => {
    if (value !== undefined) {
      setCode(value);
      onCodeChange?.(value);
    }
  }, [onCodeChange]);

  // Handle language changes
  const handleLanguageChange = useCallback((event: React.ChangeEvent<HTMLSelectElement>) => {
    const newLanguage = event.target.value as 'javascript' | 'python' | 'cpp' | 'java';
    setLanguage(newLanguage);
    onLanguageChange?.(newLanguage);
    
    // Update code template when language changes
    if (selectedQuestion?.solutionTemplate?.[newLanguage]) {
      setCode(selectedQuestion.solutionTemplate[newLanguage]);
    } else {
      setCode(defaultCodeSnippets[newLanguage]);
    }
  }, [selectedQuestion, onLanguageChange]);

  // Effect to update code when question changes
  useEffect(() => {
    if (selectedQuestion?.solutionTemplate?.[language]) {
      setCode(selectedQuestion.solutionTemplate[language]);
    }
  }, [selectedQuestion, language]);

  return (
    <div className="code-editor-container">
      <div className="editor-toolbar bg-gray-800 p-2 rounded-t-lg flex items-center justify-between">
        <select
          value={language}
          onChange={handleLanguageChange}
          className="bg-gray-700 text-white px-3 py-1 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
        >
          {supportedLanguages.map(lang => (
            <option key={lang.id} value={lang.id}>
              {lang.name}
            </option>
          ))}
        </select>
      </div>

      <div className="editor-wrapper relative h-[500px] rounded-b-lg overflow-hidden">
        {isLoading && (
          <div className="absolute inset-0 bg-gray-900 bg-opacity-50 flex items-center justify-center">
            <div className="loading-spinner"></div>
          </div>
        )}
        
        <Editor
          height="100%"
          language={language}
          value={code}
          onChange={handleEditorChange}
          onMount={handleEditorDidMount}
          options={{
            readOnly: false,
            minimap: { enabled: false },
            fontSize: 14,
            lineNumbers: 'on',
            renderWhitespace: 'selection',
            scrollBeyondLastLine: false,
            automaticLayout: true,
          }}
          loading={<div className="text-gray-400">Loading editor...</div>}
        />

        {error && (
          <div className="absolute bottom-0 left-0 right-0 bg-red-500 text-white px-4 py-2">
            {error}
          </div>
        )}
      </div>
    </div>
  );
};

export default React.memo(CodeEditor);
