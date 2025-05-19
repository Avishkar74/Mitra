import React, { useState } from 'react';
import type { TestValidationResult, TestCaseResult } from '../../types/questions';
import { AIService } from '../../services/api';

interface TestCaseValidatorProps {
  code: string;
  language: string;
  questionId: number;
  onValidationComplete?: (result: TestValidationResult) => void;
}

const TestCaseValidator: React.FC<TestCaseValidatorProps> = ({
  code,
  language,
  questionId,
  onValidationComplete
}) => {
  const [validationResult, setValidationResult] = useState<TestValidationResult | null>(null);
  const [isValidating, setIsValidating] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const validateCode = async () => {
    setIsValidating(true);
    setError(null);
    
    try {
      const result = await AIService.validateCode(code, language, questionId);
      setValidationResult(result);
      if (onValidationComplete) {
        onValidationComplete(result);
      }
    } catch (err) {
      setError('Failed to validate code. Please try again.');
      console.error('Validation error:', err);
    } finally {
      setIsValidating(false);
    }
  };

  return (
    <div className="mt-6 bg-gray-50 rounded-lg p-4">
      <h3 className="text-lg font-medium mb-4">Test Case Validation</h3>
      
      <button
        onClick={validateCode}
        disabled={isValidating}
        className={`px-4 py-2 rounded-md ${
          isValidating 
            ? 'bg-gray-400 cursor-not-allowed' 
            : 'bg-blue-600 hover:bg-blue-700 text-white'
        }`}
      >
        {isValidating ? 'Validating...' : 'Run Test Cases'}
      </button>
      
      {error && (
        <div className="mt-4 p-3 bg-red-100 text-red-700 rounded-md">
          {error}
        </div>
      )}
      
      {validationResult && (
        <div className="mt-4">
          <div 
            className={`p-3 ${
              validationResult.passed 
                ? 'bg-green-100 text-green-700' 
                : 'bg-amber-100 text-amber-700'
            } rounded-md mb-4`}
          >
            <span className="font-semibold">
              {validationResult.passed ? '✅ All tests passed!' : '❌ Some tests failed'}
            </span>
            <p>{validationResult.message}</p>
          </div>
          
          <div className="space-y-4">
            {validationResult.test_results.map((result, index) => (
              <TestCaseResultItem key={index} result={result} />
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

const TestCaseResultItem: React.FC<{ result: TestCaseResult }> = ({ result }) => {
  const [expanded, setExpanded] = useState(false);
  
  return (
    <div 
      className={`p-3 rounded-md border ${
        result.passed 
          ? 'border-green-200 bg-green-50' 
          : 'border-red-200 bg-red-50'
      }`}
    >
      <div className="flex justify-between items-center">
        <div>
          <span className="font-semibold mr-2">
            {result.passed ? '✅' : '❌'} Test Case {result.test_case_id}
          </span>
          <span className={result.passed ? 'text-green-600' : 'text-red-600'}>
            {result.passed ? 'Passed' : 'Failed'}
          </span>
        </div>
        <button 
          onClick={() => setExpanded(!expanded)}
          className="text-gray-500 hover:text-gray-700"
        >
          {expanded ? 'Hide Details' : 'Show Details'}
        </button>
      </div>
      
      {expanded && (
        <div className="mt-3 text-sm">
          <div className="grid grid-cols-3 gap-4 mb-2">
            <div>
              <p className="font-semibold">Input:</p>
              <pre className="bg-gray-100 p-2 rounded-md mt-1 overflow-x-auto">
                {typeof result.input === 'object' 
                  ? JSON.stringify(result.input, null, 2) 
                  : String(result.input)}
              </pre>
            </div>
            <div>
              <p className="font-semibold">Expected:</p>
              <pre className="bg-gray-100 p-2 rounded-md mt-1 overflow-x-auto">
                {typeof result.expected_output === 'object' 
                  ? JSON.stringify(result.expected_output, null, 2) 
                  : String(result.expected_output)}
              </pre>
            </div>
            <div>
              <p className="font-semibold">Actual:</p>
              <pre className={`p-2 rounded-md mt-1 overflow-x-auto ${
                result.passed ? 'bg-gray-100' : 'bg-red-100'
              }`}>
                {typeof result.actual_output === 'object' 
                  ? JSON.stringify(result.actual_output, null, 2) 
                  : String(result.actual_output)}
              </pre>
            </div>
          </div>
          <p className="mt-2"><span className="font-semibold">Explanation:</span> {result.message}</p>
        </div>
      )}
    </div>
  );
};

export default TestCaseValidator;
