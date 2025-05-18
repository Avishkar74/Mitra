/**
 * API service for interacting with the backend
 * Currently uses mock data, will be updated to use actual API calls later
 */

import type { CodingQuestion, AIFeedback } from '../types/questions';
import { mockQuestions, getQuestionsByDifficulty } from '../constants/mockData';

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
    await delay(1000);
    
    // Mock AI feedback (will be replaced with actual AI integration)
    return {
      type: 'general',
      message: 'Your solution looks good, but we can improve the time complexity.',
      emotion: 'positive',
      suggestion: 'Consider using a hash map to reduce the time complexity to O(n).'
    };
  },
  
  /**
   * Ask AI a question about the code
   */
  askQuestion: async (question: string, code: string, language: string): Promise<string> => {
    await delay(800);
    
    // Mock AI response (will be replaced with actual AI integration)
    return `I analyzed your question: "${question}". Your code appears to be implementing a solution correctly, but you might want to consider edge cases like empty inputs or extreme values.`;
  }
};
