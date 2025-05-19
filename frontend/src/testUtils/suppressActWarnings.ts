// Utility file to suppress React's act() warnings in tests
// This helps with concurrent rendering warnings which can be noisy in tests
// but don't actually indicate test failures

export function suppressActWarnings() {
  // Save original console.error
  const originalConsoleError = console.error;

  // Replace console.error to filter out act() warnings
  console.error = (...args: any[]) => {
    if (
      args[0] && 
      typeof args[0] === 'string' && 
      (args[0].includes('was not wrapped in act(...)') || 
       args[0].includes('inside a test was not wrapped in act'))
    ) {
      // Ignore act warnings
      return;
    }
    originalConsoleError(...args);
  };

  return () => {
    // Cleanup - restore original console.error
    console.error = originalConsoleError;
  };
}
