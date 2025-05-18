import React from 'react';

/**
 * AppLayout - Main layout component for the application
 * Handles common UI elements like header and footer
 */
const AppLayout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  return (
    <div className="app-layout">
      <header className="app-header">
        <div className="logo">
          <h1>Mitra</h1>
        </div>
        <nav className="app-nav">
          <ul>
            <li><a href="/">Home</a></li>
            <li><a href="/companion">Companion Mode</a></li>
            <li><a href="/interview">Interview Mode</a></li>
          </ul>
        </nav>
        <div className="user-profile">
          <button className="profile-button">Profile</button>
        </div>
      </header>
      
      <main className="app-content">
        {children}
      </main>
      
      <footer className="app-footer">
        <p>Mitra - Your AI Coding Companion</p>
      </footer>
    </div>
  );
};

export default AppLayout;
