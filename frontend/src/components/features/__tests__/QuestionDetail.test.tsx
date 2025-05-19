import { describe, test, expect, beforeAll, afterAll } from 'vitest';
import { render, screen, act } from '@testing-library/react';
import '@testing-library/jest-dom';
import QuestionDetail from '../QuestionDetail';
import { suppressActWarnings } from '../../../testUtils/suppressActWarnings';
import type { CodingQuestion } from '../../../types/questions';

// Setup and teardown for handling act() warnings
let restoreConsole: () => void;
beforeAll(() => {
  restoreConsole = suppressActWarnings();
});

afterAll(() => {
  if (restoreConsole) {
    restoreConsole();
  }
});

// Mock question data
const mockQuestion: CodingQuestion = {
  id: 1,
  title: 'Test Question',
  description: 'This is a detailed description of the test question',  difficulty: 'medium' as const,
  category: 'strings',
  constraints: ['Input string length <= 1000', 'Time complexity: O(n)'],
  examples: [
    { 
      input: 'example input', 
      output: 'example output', 
      explanation: 'This is an explanation of the example' 
    },    {
      input: 'another input',
      output: 'another output',
      explanation: undefined
    }
  ],
  testCases: [{ input: 'test input', output: 'test output' }],
  solutionTemplate: {
    javascript: '// JS solution',
    python: '# Python solution',
    java: '// Java solution',
    cpp: '// C++ solution'
  }
};

describe('QuestionDetail Component', () => {
  test('renders placeholder when no question is provided', () => {
    render(<QuestionDetail question={null} />);
    
    expect(screen.getByText('Select a question to view details')).toBeInTheDocument();
  });
  
  test('renders question details when a question is provided', () => {
    render(<QuestionDetail question={mockQuestion} />);
    
    // Check title is displayed
    expect(screen.getByText('Test Question')).toBeInTheDocument();
    
    // Check description is displayed
    expect(screen.getByText('This is a detailed description of the test question')).toBeInTheDocument();
    
    // Check difficulty and category badges
    expect(screen.getByText('medium')).toBeInTheDocument();
    expect(screen.getByText('strings')).toBeInTheDocument();
  });
  
  test('renders constraints when present', () => {
    render(<QuestionDetail question={mockQuestion} />);
    
    expect(screen.getByText('Constraints:')).toBeInTheDocument();
    expect(screen.getByText('Input string length <= 1000')).toBeInTheDocument();
    expect(screen.getByText('Time complexity: O(n)')).toBeInTheDocument();
  });
    test('renders examples with explanations when present', () => {
    render(<QuestionDetail question={mockQuestion} />);
    
    expect(screen.getByText('Examples:')).toBeInTheDocument();
    // Use getAllByText for elements that appear multiple times
    expect(screen.getAllByText('Input:').length).toBeGreaterThan(0);
    expect(screen.getByText('example input')).toBeInTheDocument();
    expect(screen.getAllByText('Output:').length).toBeGreaterThan(0);
    expect(screen.getByText('example output')).toBeInTheDocument();
    expect(screen.getByText('Explanation:')).toBeInTheDocument();
    expect(screen.getByText('This is an explanation of the example')).toBeInTheDocument();
    
    // Check the second example which has no explanation
    expect(screen.getByText('another input')).toBeInTheDocument();
    expect(screen.getByText('another output')).toBeInTheDocument();
  });
  
  test('renders correctly with no constraints', () => {
    const questionWithNoConstraints = {
      ...mockQuestion,
      constraints: []
    };
    
    render(<QuestionDetail question={questionWithNoConstraints} />);
    
    // Should not find Constraints section
    expect(screen.queryByText('Constraints:')).not.toBeInTheDocument();
  });
  
  test('renders correctly with no examples', () => {
    const questionWithNoExamples = {
      ...mockQuestion,
      examples: []
    };
    
    render(<QuestionDetail question={questionWithNoExamples} />);
    
    // Should not find Examples section
    expect(screen.queryByText('Examples:')).not.toBeInTheDocument();
  });
});
