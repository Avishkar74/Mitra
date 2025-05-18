import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import QuestionBrowser from '../QuestionBrowser';
import { mockQuestions } from '../../../constants/mockData';

// Mock the constants/mockData module
jest.mock('../../../constants/mockData', () => ({
  getQuestionsByDifficulty: jest.fn(),
  mockQuestions: [
    {
      id: 1,
      title: 'Test Question 1',
      description: 'This is test question 1',
      difficulty: 'easy',
      category: 'arrays',
      constraints: ['constraint 1', 'constraint 2'],
      examples: [{ input: 'input', output: 'output' }],
      testCases: [{ input: 'input', output: 'output' }],
      solutionTemplate: {
        java: 'Java template',
        python: 'Python template',
        javascript: 'JS template',
        cpp: 'C++ template'
      }
    },
    {
      id: 2,
      title: 'Test Question 2',
      description: 'This is test question 2',
      difficulty: 'medium',
      category: 'strings',
      constraints: ['constraint 1', 'constraint 2'],
      examples: [{ input: 'input', output: 'output' }],
      testCases: [{ input: 'input', output: 'output' }],
      solutionTemplate: {
        java: 'Java template',
        python: 'Python template',
        javascript: 'JS template',
        cpp: 'C++ template'
      }
    }
  ]
}));

import { getQuestionsByDifficulty } from '../../../constants/mockData';

describe('QuestionBrowser', () => {
  beforeEach(() => {
    // Reset mocks
    jest.resetAllMocks();
    // Default mock implementation
    (getQuestionsByDifficulty as jest.Mock).mockImplementation((difficulty) => {
      if (difficulty === 'easy') {
        return [mockQuestions[0]];
      } else if (difficulty === 'medium') {
        return [mockQuestions[1]];
      } else {
        return mockQuestions;
      }
    });
  });

  test('renders loading state initially', () => {
    render(<QuestionBrowser />);
    expect(screen.getByText('Loading questions...')).toBeInTheDocument();
  });

  test('renders questions after loading', async () => {
    render(<QuestionBrowser />);
    
    // Wait for loading to complete
    await waitFor(() => {
      expect(screen.queryByText('Loading questions...')).not.toBeInTheDocument();
    });
    
    // Check if questions are rendered
    expect(screen.getByText('Test Question 1')).toBeInTheDocument();
    expect(screen.getByText('Test Question 2')).toBeInTheDocument();
  });

  test('filters questions by difficulty', async () => {
    render(<QuestionBrowser />);
    
    // Wait for loading to complete
    await waitFor(() => {
      expect(screen.queryByText('Loading questions...')).not.toBeInTheDocument();
    });
    
    // Click on Easy filter
    fireEvent.click(screen.getByText(/^Easy/));
    
    // It should call getQuestionsByDifficulty with 'easy'
    expect(getQuestionsByDifficulty).toHaveBeenCalledWith('easy');
    
    // Wait for filtered results
    await waitFor(() => {
      expect(screen.getByText('Test Question 1')).toBeInTheDocument();
      expect(screen.queryByText('Test Question 2')).not.toBeInTheDocument();
    });
  });

  test('shows error state when loading fails', async () => {
    // Mock the function to throw an error
    (getQuestionsByDifficulty as jest.Mock).mockImplementation(() => {
      throw new Error('Failed to load questions');
    });
    
    render(<QuestionBrowser />);
    
    // Wait for error state
    await waitFor(() => {
      expect(screen.getByText('Failed to load questions. Please try again.')).toBeInTheDocument();
    });
    
    // Check if retry button is present
    expect(screen.getByText('Retry')).toBeInTheDocument();
  });

  test('calls onQuestionSelect when a question is clicked', async () => {
    const mockOnQuestionSelect = jest.fn();
    render(<QuestionBrowser onQuestionSelect={mockOnQuestionSelect} />);
    
    // Wait for loading to complete
    await waitFor(() => {
      expect(screen.queryByText('Loading questions...')).not.toBeInTheDocument();
    });
    
    // Click on a question
    fireEvent.click(screen.getByText('Test Question 1'));
    
    // Check if onQuestionSelect was called with the correct question
    expect(mockOnQuestionSelect).toHaveBeenCalledWith(mockQuestions[0]);
  });
});
