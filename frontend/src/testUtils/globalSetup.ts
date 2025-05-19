// Global setup for all tests
import { vi } from 'vitest';
import { suppressActWarnings } from './suppressActWarnings';

// Extend globalThis for TypeScript
declare global {
  var __VITEST_AFTER_ALL__: () => void;
}

// Automatically suppress act warnings for all tests
const restoreConsole = suppressActWarnings();

// Cleanup function to run after all tests
globalThis.__VITEST_AFTER_ALL__ = () => {
  console.log('Global test cleanup: Restoring console');
  if (restoreConsole) {
    restoreConsole();
  }
};

// Configure vi.mock with a handler that addresses errors
vi.mock = new Proxy(vi.mock, {
  apply(target, thisArg, args) {
    try {
      return Reflect.apply(target, thisArg, args);
    } catch (e) {
      console.warn(`Error in vi.mock for ${args[0]}:`, e);
      return undefined;
    }
  },
});

// Additional test configuration can be added here
console.log('Global test setup complete');
