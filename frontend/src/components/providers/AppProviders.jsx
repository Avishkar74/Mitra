import React from 'react';
import { ChakraProvider } from '@chakra-ui/react';
import { BrowserRouter as Router } from 'react-router-dom';

/**
 * AppProviders - Component that wraps the application with necessary providers
 */
const AppProviders = ({ children }) => {
  return (
    <ChakraProvider>
      <Router>{children}</Router>
    </ChakraProvider>
  );
};

export default AppProviders;
