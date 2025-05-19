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
 * Handles language selection and code editing.
 * This is the single source of truth for language selection in the application.
 */
const CodeEditor: React.FC<CodeEditorProps> = ({ 
  selectedQuestion, 
  onCodeChange, 
  onLanguageChange 
}) => {
  const [language, setLanguage] = useState<'javascript' | 'python' | 'cpp' | 'java'>('javascript');
  const [code, setCode] = useState<string>('// Write your code here');
  const [isLoading, setIsLoading] = useState(true);
  const editorRef = useRef<editor.IStandaloneCodeEditor | null>(null);

  // Languages supported in the editor with their Monaco identifiers
  const supportedLanguages = [
    { id: 'javascript' as const, name: 'JavaScript', monacoId: 'javascript' },
    { id: 'python' as const, name: 'Python', monacoId: 'python' },
    { id: 'cpp' as const, name: 'C++', monacoId: 'cpp' },
    { id: 'java' as const, name: 'Java', monacoId: 'java' },
  ];

  // Default code snippets for each language with proper Two Sum templates
  const defaultCodeSnippets = {
    javascript: `/**
 * @param {number[]} numbers - Array of integers
 * @param {number} target - Target sum to find
 * @return {number[]} - Indices of the two numbers that add up to target
 */
function twoSum(numbers, target) {
    // Create a map to store number -> index
    const numMap = new Map();
    
    // Iterate through the array
    for (let i = 0; i < numbers.length; i++) {
        const complement = target - numbers[i];
        
        // Check if we have seen the complement before
        if (numMap.has(complement)) {
            // Return the indices of the two numbers
            return [numMap.get(complement), i];
        }
        
        // Store the current number and its index
        numMap.set(numbers[i], i);
    }
    
    // No solution found (shouldn't happen per problem constraints)
    return [];
}`,
    python: `def twoSum(numbers: List[int], target: int) -> List[int]:
    # Create a dictionary to store number -> index
    num_map = {}
    
    # Iterate through the array
    for i, num in enumerate(numbers):
        complement = target - num
        
        # Check if we have seen the complement before
        if complement in num_map:
            # Return the indices of the two numbers
            return [num_map[complement], i]
            
        # Store the current number and its index
        num_map[num] = i
    
    # No solution found (shouldn't happen per problem constraints)
    return []`,
    cpp: `class Solution {
public:
    vector<int> twoSum(vector<int>& numbers, int target) {
        // Create a hash map to store number -> index
        unordered_map<int, int> numMap;
        
        // Iterate through the array
        for (int i = 0; i < numbers.size(); i++) {
            int complement = target - numbers[i];
            
            // Check if we have seen the complement before
            if (numMap.find(complement) != numMap.end()) {
                // Return the indices of the two numbers
                return {numMap[complement], i};
            }
            
            // Store the current number and its index
            numMap[numbers[i]] = i;
        }
        
        // No solution found (shouldn't happen per problem constraints)
        return {};
    }
};`,
    java: `class Solution {
    public int[] twoSum(int[] numbers, int target) {
        // Create a hash map to store number -> index
        Map<Integer, Integer> numMap = new HashMap<>();
        
        // Iterate through the array
        for (int i = 0; i < numbers.length; i++) {
            int complement = target - numbers[i];
            
            // Check if we have seen the complement before
            if (numMap.containsKey(complement)) {
                // Return the indices of the two numbers
                return new int[] {numMap.get(complement), i};
            }
            
            // Store the current number and its index
            numMap.put(numbers[i], i);
        }
        
        // No solution found (shouldn't happen per problem constraints)
        return new int[] {};
    }
}`
  };

  // Language selection handler - this is the single source of truth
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

  // Handle editor changes
  const handleEditorChange: OnChange = useCallback((value) => {
    setCode(value || '');
    onCodeChange?.(value || '');
  }, [onCodeChange]);

  // Handle editor mounting
  const handleEditorDidMount: OnMount = useCallback((editor) => {
    editorRef.current = editor;
    setIsLoading(false);
  }, []);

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
          aria-label="Select programming language"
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
          theme="vs-dark"
        />
      </div>
    </div>
  );
};

export default React.memo(CodeEditor);
