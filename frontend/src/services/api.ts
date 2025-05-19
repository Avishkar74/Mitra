/**
 * API service for interacting with the backend
 * Provides functions for interacting with the backend API
 */

import type { CodingQuestion, AIFeedback, TestValidationResult } from '../types/questions';
import { mockQuestions, getQuestionsByDifficulty } from '../constants/mockData';

// API base URL - adjust for different environments
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// Mock delay to simulate API calls
const delay = (ms: number) => new Promise(resolve => setTimeout(resolve, ms));

export const QuestionService = {
  /**
   * Get all questions
   */
  getAllQuestions: async (): Promise<CodingQuestion[]> => {
    // Simulate API delay
    await delay(500);
    return mockQuestions;
  },
  
  /**
   * Get questions by difficulty
   */
  getQuestionsByDifficulty: async (difficulty: 'easy' | 'medium' | 'hard'): Promise<CodingQuestion[]> => {
    await delay(300);
    return getQuestionsByDifficulty(difficulty);
  },
  
  /**
   * Get a specific question by ID
   */
  getQuestionById: async (id: number): Promise<CodingQuestion | undefined> => {
    await delay(200);
    return mockQuestions.find(q => q.id === id);
  },
  
  /**
   * Search questions by query string
   */
  searchQuestions: async (query: string): Promise<CodingQuestion[]> => {
    await delay(300);
    const lowercaseQuery = query.toLowerCase();
    return mockQuestions.filter(q => 
      q.title.toLowerCase().includes(lowercaseQuery) || 
      q.description.toLowerCase().includes(lowercaseQuery)
    );
  }
};

export const AIService = {
  /**
   * Submit code for AI analysis
   * Returns feedback from the AI
   */
  submitCodeForAnalysis: async (
    code: string, 
    language: string, 
    questionId: number
  ): Promise<AIFeedback> => {
    try {
      const response = await fetch(`${API_BASE_URL}/ai/analyze-code`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          code,
          language,
          question_id: questionId
        })
      });
      
      const data = await response.json();
      
      if (!data.success) {
        throw new Error(data.message || 'Error analyzing code');
      }
      
      const feedback = data.data;
      return {
        type: feedback.feedback_type,
        message: feedback.message,
        emotion: feedback.emotion,
        suggestion: feedback.suggestions?.join('\n') || '',
        codeIssues: feedback.code_issues?.map(issue => ({
          lineNumber: issue.line_number,
          message: issue.message,
          suggestion: issue.suggestion || ''
        })) || []
      };
    } catch (error) {
      console.error('Error analyzing code:', error);
      // Fallback to a default response in case of error
      return {
        type: 'error',
        message: 'Sorry, I encountered an error analyzing your code. Please try again later.',
        emotion: 'concerned',
        suggestion: 'Please check your network connection and try again.'
      };
    }
  },
  
  /**
   * Validate code against test cases
   */
  validateCode: async (
    code: string,
    language: string,
    questionId: number
  ): Promise<TestValidationResult> => {
    try {
      const response = await fetch(`${API_BASE_URL}/ai/validate-code`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          code,
          language,
          question_id: questionId
        })
      });
      
      const data = await response.json();
      
      if (!data.success) {
        throw new Error(data.message || 'Error validating code');
      }
      
      return data.data;
    } catch (error) {
      console.error('Error validating code:', error);
      return {
        passed: false,
        message: 'Error validating code: Network or server error',
        test_results: []
      };
    }
  },
  
  /**
   * Ask AI a question about the code
   */
  askQuestion: async (
    question: string, 
    code?: string, 
    language?: string, 
    questionId?: number
  ): Promise<string> => {
    try {
      const response = await fetch(`${API_BASE_URL}/ai/ask`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          question,
          code_snippet: code,
          language,
          question_id: questionId
        })
      });
      
      const data = await response.json();
      
      if (!data.success) {
        throw new Error(data.message || 'Error getting AI response');
      }
      
      return data.data.answer;
    } catch (error) {
      console.error('Error asking AI question:', error);
      return 'Sorry, I encountered an error processing your question. Please try again later.';
    }
  }
};
