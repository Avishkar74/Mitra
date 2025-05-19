import React from 'react';
import { Link } from 'react-router-dom';

/**
 * AppLayout - Main layout component for the application
 * Handles common UI elements like header and footer
 */
const AppLayout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-gray-800 to-gray-900">
      <header className="sticky top-0 z-50 backdrop-blur-md bg-gray-900/80 border-b border-white/10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex-shrink-0">
              <h1 className="text-2xl font-bold bg-gradient-to-r from-purple-400 to-pink-400 bg-clip-text text-transparent">
                Mitra
              </h1>
            </div>
            
            <nav className="hidden md:block">
              <ul className="flex space-x-8">
                <li>
                  <Link to="/" className="text-gray-300 hover:text-white transition-colors duration-200">
                    Home
                  </Link>
                </li>
                <li>
                  <Link to="/solve" className="text-gray-300 hover:text-white transition-colors duration-200">
                    Solve with Buddy
                  </Link>
                </li>
                <li>
                  <Link to="/interview" className="text-gray-300 hover:text-white transition-colors duration-200">
                    Interview Mode
                  </Link>
                </li>
                <li>
                  <Link to="/speech" className="text-gray-300 hover:text-white transition-colors duration-200">
                    Web Speech
                  </Link>
                </li>
              </ul>
            </nav>
            
            <div>
              <button className="px-4 py-2 rounded-lg bg-gradient-to-r from-purple-600 to-purple-700 text-white hover:from-purple-700 hover:to-purple-800 transition-all duration-300 shadow-lg hover:shadow-purple-500/20 focus:outline-none focus:ring-2 focus:ring-purple-500 focus:ring-opacity-50">
                Profile
              </button>
            </div>
          </div>
        </div>
      </header>
      
      <main className="min-h-[calc(100vh-4rem)]">
        {children}
      </main>
      
      <footer className="backdrop-blur-md bg-gray-900/80 border-t border-white/10 py-4">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <p className="text-center text-gray-400">
            Mitra - Your AI Coding Companion
          </p>
        </div>
      </footer>
    </div>
  );
};

export default AppLayout;
