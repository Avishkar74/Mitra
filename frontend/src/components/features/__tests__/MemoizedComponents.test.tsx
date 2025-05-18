import React from 'react';
import { render, screen } from '@testing-library/react';
import AIFeedback from '../AIFeedback';
import AvatarDisplay from '../AvatarDisplay';

// Mock data for testing
const mockFeedback = [
  { type: 'ai' as const, message: 'Hello, how can I help you?', timestamp: Date.now() - 5000 },
  { type: 'user' as const, message: 'How do I solve this problem?', timestamp: Date.now() - 4000 },
  { type: 'ai' as const, message: 'First, understand the requirements.', timestamp: Date.now() - 2000 },
];

const mockQuestion = {
  id: 1,
  title: 'Test Question',
  description: 'Test description',
  difficulty: 'medium' as 'easy' | 'medium' | 'hard',
  category: 'arrays',
  constraints: [],
  examples: [{ input: 'example input', output: 'example output', explanation: 'explanation' }],
  testCases: [{ input: 'test input', output: 'test output' }],
  solutionTemplate: {
    javascript: '// JS solution',
    python: '# Python solution',
    java: '// Java solution',
    cpp: '// C++ solution'
  }
};

describe('Memoized Components', () => {
  describe('AIFeedback Component', () => {
    test('renders feedback messages correctly', () => {
      render(<AIFeedback feedback={mockFeedback} isThinking={false} />);
      
      expect(screen.getByText('Hello, how can I help you?')).toBeInTheDocument();
      expect(screen.getByText('How do I solve this problem?')).toBeInTheDocument();
      expect(screen.getByText('First, understand the requirements.')).toBeInTheDocument();
    });

    test('shows thinking indicator when isThinking is true', () => {
      render(<AIFeedback feedback={mockFeedback} isThinking={true} />);
      
      expect(screen.getByText('Thinking...')).toBeInTheDocument();
    });
    
    test('maintains proper message order', () => {
      const { container } = render(<AIFeedback feedback={mockFeedback} isThinking={false} />);
      
      const messages = container.querySelectorAll('.message');
      expect(messages.length).toBe(3);
      
      // Check that the order is preserved (by checking classes for ai vs user messages)
      expect(messages[0].classList.contains('bg-blue-100')).toBeTruthy(); // AI message
      expect(messages[1].classList.contains('bg-gray-100')).toBeTruthy(); // User message
      expect(messages[2].classList.contains('bg-blue-100')).toBeTruthy(); // AI message
    });
  });
  
  describe('AvatarDisplay Component', () => {
    test('renders with correct emotion', () => {
      render(
        <AvatarDisplay 
          emotion="positive"
          isSpeaking={false}
          selectedQuestion={null}
          currentCode=""
          currentLanguage="javascript"
        />
      );
      
      // Since AvatarDisplay uses AvatarPlaceholder which renders an emoji,
      // we check for the container and its accessibility attributes
      const avatarDisplay = screen.getByRole('img');
      expect(avatarDisplay).toBeInTheDocument();
      expect(avatarDisplay.getAttribute('aria-label')).toContain('positive expression');
    });
    
    test('shows selected question when provided', () => {
      render(
        <AvatarDisplay 
          emotion="neutral"
          isSpeaking={false}
          selectedQuestion={mockQuestion}
          currentCode=""
          currentLanguage="javascript"
        />
      );
      
      expect(screen.getByText('Helping with: Test Question')).toBeInTheDocument();
    });
    
    test('shows code analysis indicator when code is present', () => {
      render(
        <AvatarDisplay 
          emotion="neutral"
          isSpeaking={false}
          selectedQuestion={null}
          currentCode="function testCode() { return true; }"
          currentLanguage="javascript"
        />
      );
      
      expect(screen.getByText('Analyzing javascript code')).toBeInTheDocument();
    });
    
    test('shows speaking state correctly', () => {
      render(
        <AvatarDisplay 
          emotion="neutral"
          isSpeaking={true}
          selectedQuestion={null}
          currentCode=""
          currentLanguage="javascript"
        />
      );
      
      const avatarDisplay = screen.getByRole('img');
      expect(avatarDisplay.getAttribute('aria-label')).toContain('currently speaking');
    });
  });
});
