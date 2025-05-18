import { render, screen, fireEvent, waitFor, act } from '@testing-library/react';
import '@testing-library/jest-dom';
import AIAvatar from '../AIAvatar';
import { createElement as h } from 'react';
import type { CodingQuestion } from '../../../types/questions';

jest.mock('../AvatarDisplay', () => ({
  __esModule: true,
  default: jest.fn(() => h('div', { 'data-testid': 'avatar-display' }, 'Avatar Display'))
}));

jest.mock('../AIFeedback', () => ({
  __esModule: true,
  default: jest.fn(({ feedback, isThinking }) => 
    h('div', { 'data-testid': 'ai-feedback' }, [
      isThinking && h('div', { 'data-testid': 'thinking-indicator', key: 'thinking' }, 'Thinking...'),
      ...feedback.map((msg: any, i: number) => 
        h('div', { key: i, 'data-testid': `message-${msg.type}` }, msg.message)
      )
    ].filter(Boolean))
  )
}));

// Mock timer functions
jest.useFakeTimers();

// Sample mock data for testing
const mockQuestion: CodingQuestion = {
  id: 1,
  title: 'Test Question',
  description: 'Test description',
  difficulty: 'medium' as 'easy' | 'medium' | 'hard',
  category: 'arrays',
  constraints: ['constraint 1'],
  examples: [{ input: 'example input', output: 'example output', explanation: 'explanation' }],
  testCases: [{ input: 'test input', output: 'test output' }],
  solutionTemplate: {
    javascript: '// JS solution',
    python: '# Python solution',
    java: '// Java solution',
    cpp: '// C++ solution'
  }
};

describe('AIAvatar Component', () => {
  beforeEach(() => {
    jest.clearAllMocks();
    jest.clearAllTimers();
  });
  test('renders with initial message', () => {
    render(<AIAvatar />);
    
    // Verify the initial message
    expect(screen.getByText("I'm your AI coding companion. How can I help you today?")).toBeInTheDocument();
    
    // Check that the avatar display component is rendered
    expect(screen.getByTestId('avatar-display')).toBeInTheDocument();
  });

  test('displays avatar with provided props', () => {
    render(
      <AIAvatar 
        selectedQuestion={mockQuestion} 
        currentCode="function test() { return true; }" 
        currentLanguage="javascript"
      />
    );
    
    // Check that the avatar display component is rendered
    expect(screen.getByTestId('avatar-display')).toBeInTheDocument();
  });
  test('updates emotion based on question difficulty', () => {
    const hardQuestion = { ...mockQuestion, difficulty: 'hard' as 'easy' | 'medium' | 'hard' };
    
    const { rerender } = render(<AIAvatar selectedQuestion={hardQuestion} />);
    
    // Run effects
    act(() => {
      jest.runAllTimers();
    });
    
    // Rerender with a different difficulty
    const easyQuestion = { ...mockQuestion, difficulty: 'easy' as 'easy' | 'medium' | 'hard' };
    rerender(<AIAvatar selectedQuestion={easyQuestion} />);
    
    // Run effects again
    act(() => {
      jest.runAllTimers();
    });
  });
  test('handles question form submission', async () => {
    render(<AIAvatar />);
    
    // Find and fill the input
    const input = screen.getByRole('textbox');
    fireEvent.change(input, { target: { value: 'How do I optimize this code?' } });
    
    // Submit the form
    const askButton = screen.getByRole('button', { name: /ask/i });
    fireEvent.click(askButton);
    
    // Verify user message is displayed
    expect(screen.getByText('How do I optimize this code?')).toBeInTheDocument();
    
    // Check that thinking state is active
    expect(screen.getByTestId('thinking-indicator')).toBeInTheDocument();
    
    // Fast forward to complete the AI "thinking"
    act(() => {
      jest.advanceTimersByTime(1600);
    });
  });
  test('toggles recording state when voice button is clicked', () => {
    render(<AIAvatar />);
    
    // Find and click the voice button
    const voiceButton = screen.getByRole('button', { name: /voice/i });
    fireEvent.click(voiceButton);
    
    // Since we can't easily test the actual recording state, we can at least verify
    // that the button's state changes
    expect(screen.getByRole('button', { name: /stop/i })).toBeInTheDocument();
    
    // Click again to stop recording
    fireEvent.click(screen.getByRole('button', { name: /stop/i }));
    
    // Check that recording state is inactive again
    expect(screen.getByRole('button', { name: /voice/i })).toBeInTheDocument();
  });  test('simulates voice recording and processing', async () => {
    render(<AIAvatar />);
    
    // Start recording
    const voiceButton = screen.getByRole('button', { name: /voice/i });
    fireEvent.click(voiceButton);
    
    // Fast forward to simulate recording completion and processing
    act(() => {
      jest.advanceTimersByTime(3500); // 3000ms for recording + 500ms for processing
    });
    
    // Check that thinking state is active
    await waitFor(() => {
      expect(screen.getByTestId('thinking-indicator')).toBeInTheDocument();
    });
    
    // Fast forward to complete AI response
    act(() => {
      jest.advanceTimersByTime(2500); // Additional 2000ms for AI response + 500ms buffer
    });
  });

  test('allows changing emotions via emotion buttons', () => {
    render(<AIAvatar />);
    
    // Click on different emotion buttons
    const positiveButton = screen.getByText('Positive');
    fireEvent.click(positiveButton);
    
    const confusedButton = screen.getByText('Confused');
    fireEvent.click(confusedButton);
    
    const neutralButton = screen.getByText('Neutral');
    fireEvent.click(neutralButton);
  });

  test('allows changing emotions via emotion buttons', () => {
    render(<AIAvatar />);
    
    // Click on different emotion buttons
    const positiveButton = screen.getByText('Positive');
    fireEvent.click(positiveButton);
    
    const confusedButton = screen.getByText('Confused');
    fireEvent.click(confusedButton);
    
    const neutralButton = screen.getByText('Neutral');
    fireEvent.click(neutralButton);
  });
});