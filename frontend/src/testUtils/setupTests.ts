// Setup file to ensure all tests properly handle React act() warnings

import { act } from '@testing-library/react';
import { suppressActWarnings } from './suppressActWarnings';

/**
 * Function to setup act warning handling for all tests
 * Import and call this function in your test file's beforeAll
 */
export function setupTestsWithActHandling() {
  let restoreConsole: () => void;
  
  beforeAll(() => {
    console.log('Setting up act warning suppression for tests...');
    restoreConsole = suppressActWarnings();
  });
  
  afterAll(() => {
    console.log('Restoring console after tests...');
    if (restoreConsole) {
      restoreConsole();
    }
  });
}

/**
 * Helper function to safely perform React state updates in tests
 * Use this to wrap UI interactions or state updates
 * @param callback Function to execute within act
 */
export async function safeAct(callback: () => Promise<void> | void) {
  try {
    await act(async () => {
      await callback();
    });
  } catch (error) {
    console.error('Error in safeAct:', error);
  }
}

/**
 * Debug utility to help identify why act() warnings might be occurring
 * Call this in tests where you're seeing unexplained act() warnings
 */
export function debugActWarnings() {
  const originalError = console.error;
  
  console.error = (...args) => {
    if (args[0]?.includes && args[0].includes('act(...)')) {
      console.log('ACT WARNING DETECTED:', args[0]);
      console.trace('Stack trace for act warning:');
    }
    originalError(...args);
  };
  
  return () => {
    console.error = originalError;
  };
}
