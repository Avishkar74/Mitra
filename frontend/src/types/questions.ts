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

export interface AIFeedback {
  type: 'syntax' | 'logic' | 'efficiency' | 'bestPractice' | 'general';
  message: string;
  code?: string;
  lineNumber?: number;
  suggestion?: string;
  emotion?: 'neutral' | 'positive' | 'concerned' | 'surprised' | 'confused';
}

export interface FeedbackMessage {
  type: 'ai' | 'user';
  message: string;
  timestamp: number;
}
