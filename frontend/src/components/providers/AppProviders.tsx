import React, { ReactNode } from 'react';

interface AppProvidersProps {
  children: ReactNode;
}

/**
 * Application providers wrapper component
 * Wraps all global context providers in a single component
 */
const AppProviders: React.FC<AppProvidersProps> = ({ children }) => {
  return (
    <>
      {/* Add your global context providers here */}
      {children}
    </>
  );
};

export default AppProviders;
