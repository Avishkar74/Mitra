import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import RiveAvatar from '../RiveAvatar';
import '@testing-library/jest-dom';

// Mock the @rive-app/react-canvas module
vi.mock('@rive-app/react-canvas', () => ({
  useRive: vi.fn(() => ({
    rive: {
      stateMachineInputs: () => ([
        { name: 'Emotion', value: 0 },
        { name: 'isSpeaking', value: false }
      ])
    },
    RiveComponent: () => <div data-testid="mock-rive-component">Rive Animation</div>
  })),
  Layout: class Layout {
    constructor() {
      return {};
    }
  },
  Fit: {
    Contain: 'contain'
  },
  Alignment: {
    Center: 'center'
  }
}));

describe('RiveAvatar', () => {
  const mockOnError = vi.fn();
  
  beforeEach(() => {
    mockOnError.mockClear();
  });

  it('renders without crashing', () => {
    render(<RiveAvatar emotion="neutral" isSpeaking={false} onError={mockOnError} />);
    expect(screen.getByTestId('mock-rive-component')).toBeInTheDocument();
  });

  it('sets correct aria-label based on props', () => {
    render(<RiveAvatar emotion="positive" isSpeaking={true} onError={mockOnError} />);
    const container = screen.getByRole('img');
    expect(container).toHaveAttribute('aria-label', 'AI avatar showing positive emotion and speaking');
  });

  it('applies custom dimensions when provided', () => {
    render(<RiveAvatar emotion="neutral" isSpeaking={false} width={400} height={400} onError={mockOnError} />);
    const container = screen.getByRole('img');
    expect(container).toHaveStyle({ width: '400px', height: '400px' });
  });

  it('uses default dimensions when not provided', () => {
    render(<RiveAvatar emotion="neutral" isSpeaking={false} onError={mockOnError} />);
    const container = screen.getByRole('img');
    expect(container).toHaveStyle({ width: '300px', height: '300px' });
  });

  it('shows loading state when loading', () => {
    // Mock useRive to return no rive instance initially
    const mockUseRive = vi.spyOn(require('@rive-app/react-canvas'), 'useRive');
    mockUseRive.mockImplementationOnce(() => ({
      rive: null,
      RiveComponent: () => <div>Loading...</div>
    }));

    render(<RiveAvatar emotion="neutral" isSpeaking={false} onError={mockOnError} />);
    expect(screen.getByRole('status')).toBeInTheDocument();
  });

  it('handles load errors gracefully', async () => {
    // Mock useRive to simulate an error
    const mockUseRive = vi.spyOn(require('@rive-app/react-canvas'), 'useRive');
    const mockError = new Error('Failed to load animation');
      mockUseRive.mockImplementationOnce(() => {
      // Simulate error after a small delay
      setTimeout(() => onLoadError(mockError), 0);
      return {
        rive: null,
        RiveComponent: () => <div>Error</div>
      };
    });

    render(<RiveAvatar emotion="neutral" isSpeaking={false} onError={mockOnError} />);
    
    await waitFor(() => {
      expect(mockOnError).toHaveBeenCalledWith(mockError);
      expect(screen.getByText(/Failed to load avatar/i)).toBeInTheDocument();
    });
  });

  it('sets data-emotion attribute correctly', () => {
    render(<RiveAvatar emotion="confused" isSpeaking={false} onError={mockOnError} />);
    const container = screen.getByRole('img');
    expect(container).toHaveAttribute('data-emotion', 'confused');
  });

  it('sets data-speaking attribute correctly', () => {
    render(<RiveAvatar emotion="neutral" isSpeaking={true} onError={mockOnError} />);
    const container = screen.getByRole('img');
    expect(container).toHaveAttribute('data-speaking', 'true');
  });

  it('applies retry functionality on error', async () => {
    const user = userEvent.setup();
    const reloadSpy = vi.spyOn(window.location, 'reload');
    
    // Mock useRive to simulate an error
    const mockUseRive = vi.spyOn(require('@rive-app/react-canvas'), 'useRive');    mockUseRive.mockImplementationOnce(() => {
      // Simulate error after a small delay
      setTimeout(() => onLoadError(new Error('Failed to load animation')), 0);
      return {
        rive: null,
        RiveComponent: () => <div>Error</div>
      };
    });

    render(<RiveAvatar emotion="neutral" isSpeaking={false} onError={mockOnError} />);
    
    const retryButton = await screen.findByText('Retry');
    await user.click(retryButton);
    
    expect(reloadSpy).toHaveBeenCalled();
  });
});
