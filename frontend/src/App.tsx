import './App.css'
import { Routes, Route, Navigate } from 'react-router-dom'
import AppLayout from './components/layout/AppLayout'
import CompanionMode from './pages/CompanionMode'
import DashboardPage from './pages/DashboardPage'
import WebSpeechDemoPage from './pages/WebSpeechDemoPage'
import ErrorBoundary from './components/common/ErrorBoundary'
import AppProviders from './components/providers/AppProviders'

function App() {
  return (
    <ErrorBoundary
      fallback={
        <div className="p-8 flex flex-col items-center justify-center min-h-screen">
          <h1 className="text-2xl font-bold text-red-800 mb-4">Something went wrong</h1>
          <p className="mb-6 text-center">We encountered an unexpected error. Please try refreshing the page.</p>
          <button
            onClick={() => window.location.reload()}
            className="px-6 py-2 bg-red-600 text-white rounded-md hover:bg-red-700"
          >
            Refresh Page
          </button>
        </div>
      }
    >
      <AppProviders>
        <AppLayout>
          <Routes>
            <Route path="/" element={<DashboardPage />} />
            <Route path="/solve" element={<CompanionMode />} />
            <Route path="/speech" element={<WebSpeechDemoPage />} />
            <Route path="*" element={<Navigate to="/" />} />
          </Routes>
        </AppLayout>
      </AppProviders>
    </ErrorBoundary>
  )
}

export default App
