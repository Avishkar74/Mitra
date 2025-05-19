/**
 * Types for the coding questions and related interfaces
 */

export interface TestCase {
  input: string;
  output: string;
  explanation?: string;
}

export interface CodingQuestion {
  id: number;
  title: string;
  description: string;
  difficulty: 'easy' | 'medium' | 'hard';
  category: string;
  constraints: string[];
  examples: {
    input: string;
    output: string;
    explanation?: string;
  }[];
  testCases: TestCase[];
  solutionTemplate: {
    java: string;
    python: string;
    javascript: string;
    cpp: string;
  };
}

export interface CodeIssue {
  lineNumber?: number;
  message: string;
  suggestion?: string;
}

export interface AIFeedback {
  type: 'syntax' | 'logic' | 'efficiency' | 'bestPractice' | 'general' | 'error';
  message: string;
  code?: string;
  codeIssues?: CodeIssue[];
  suggestion?: string;
  emotion?: 'neutral' | 'positive' | 'concerned' | 'surprised' | 'confused';
}

export interface TestCaseResult {
  test_case_id: string;
  passed: boolean;
  input: any;
  expected_output: any;
  actual_output: any;
  message: string;
}

export interface TestValidationResult {
  passed: boolean;
  message: string;
  test_results: TestCaseResult[];
}

export interface FeedbackMessage {
  type: 'ai' | 'user';
  message: string;
  timestamp: number;
}
