// Import Vitest testing utilities
import { describe, it, expect, beforeEach, afterEach, beforeAll, afterAll, vi } from 'vitest';
import { render, screen, act } from '@testing-library/react';
import '@testing-library/jest-dom';
import AIFeedback from '../AIFeedback';
import AvatarDisplay from '../AvatarDisplay';
import { suppressActWarnings } from '../../../testUtils/suppressActWarnings';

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

// Mock data for testing
const mockFeedback = [
  { type: 'ai' as const, message: 'Hello, how can I help you?', timestamp: Date.now() - 5000 },
  { type: 'user' as const, message: 'How do I solve this problem?', timestamp: Date.now() - 4000 },
  { type: 'ai' as const, message: 'First, understand the requirements.', timestamp: Date.now() - 2000 },
];

const mockQuestion = {
  id: 1,
  title: 'Test Question',
  description: 'Test description',  difficulty: 'medium' as const,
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
  // Setup and teardown for tests
  beforeEach(() => {
    // Use a stable timestamp to ensure consistent rendering
    vi.spyOn(Date, 'now').mockImplementation(() => 1589642400000);
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });
  
  describe('AIFeedback Component', () => {
    it('renders feedback messages correctly', async () => {
      await act(async () => {
        render(<AIFeedback feedback={mockFeedback} isThinking={false} />);
      });
      
      expect(screen.getByText('Hello, how can I help you?')).toBeInTheDocument();
      expect(screen.getByText('How do I solve this problem?')).toBeInTheDocument();
      expect(screen.getByText('First, understand the requirements.')).toBeInTheDocument();
    });    it('shows thinking indicator when isThinking is true', async () => {
      await act(async () => {
        render(<AIFeedback feedback={mockFeedback} isThinking={true} />);
      });
      
      expect(screen.getByText('Thinking...')).toBeInTheDocument();
    });
    
    it('maintains proper message order', async () => {      const { container } = render(<AIFeedback feedback={mockFeedback} isThinking={false} />);
      await act(async () => {
        // Wait for any pending updates
      });
      
      const messages = container.querySelectorAll('.message');
      expect(messages.length).toBe(3);
      
      // Check that the order is preserved (by checking classes for ai vs user messages)
      expect(messages[0].classList.contains('bg-blue-100')).toBeTruthy(); // AI message
      expect(messages[1].classList.contains('bg-gray-100')).toBeTruthy(); // User message
      expect(messages[2].classList.contains('bg-blue-100')).toBeTruthy(); // AI message
    });

    it('handles empty feedback gracefully', async () => {
      await act(async () => {
        render(<AIFeedback feedback={[]} isThinking={false} />);
      });
      
      // There should be no messages displayed
      const messagesContainer = screen.getByRole('list', { name: /feedback messages/i });
      expect(messagesContainer).toBeInTheDocument();
      expect(messagesContainer.children.length).toBe(0);
    });
  });
  
  describe('AvatarDisplay Component', () => {
    it('renders with correct emotion', async () => {
      await act(async () => {
        render(
          <AvatarDisplay 
            emotion="positive"
            isSpeaking={false}
            selectedQuestion={null}
            currentCode=""
            currentLanguage="javascript"
          />
        );
      });
      
      const avatarDisplay = screen.getByRole('img');
      expect(avatarDisplay).toBeInTheDocument();
      expect(avatarDisplay.getAttribute('aria-label')).toContain('positive expression');    });
    
    it('shows selected question when provided', async () => {
      await act(async () => {
        render(
          <AvatarDisplay 
            emotion="neutral"
            isSpeaking={false}
            selectedQuestion={mockQuestion}
            currentCode=""
            currentLanguage="javascript"
          />
        );
      });
      
      expect(screen.getByText('Helping with: Test Question')).toBeInTheDocument();
    });
    
    it('shows code analysis indicator when code is present', async () => {
      await act(async () => {
        render(
          <AvatarDisplay 
            emotion="neutral"
            isSpeaking={false}
            selectedQuestion={null}
            currentCode="function testCode() { return true; }"
            currentLanguage="javascript"
          />
        );
      });
      
      expect(screen.getByText('Analyzing javascript code')).toBeInTheDocument();
    });
    
    it('shows speaking state correctly', async () => {
      await act(async () => {
        render(
          <AvatarDisplay 
            emotion="neutral"
            isSpeaking={true}
            selectedQuestion={null}
            currentCode=""
            currentLanguage="javascript"
          />
        );
      });
      
      const avatarDisplay = screen.getByRole('img');
      expect(avatarDisplay.getAttribute('aria-label')).toContain('currently speaking');
    });

    it('handles different languages correctly', async () => {
      await act(async () => {
        render(
          <AvatarDisplay 
            emotion="neutral"
            isSpeaking={false}
            selectedQuestion={null}
            currentCode="def test_function(): pass"
            currentLanguage="python"
          />
        );
      });
      
      expect(screen.getByText('Analyzing python code')).toBeInTheDocument();
    });
  });
});
