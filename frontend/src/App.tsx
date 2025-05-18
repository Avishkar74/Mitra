import './App.css'
import AppLayout from './components/layout/AppLayout'
import CompanionMode from './pages/CompanionMode'
import ErrorBoundary from './components/common/ErrorBoundary'

function App() {
  // The app is currently only showing CompanionMode
  // In the future, this will manage navigation between different modes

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
      <AppLayout>
        <CompanionMode />
      </AppLayout>
    </ErrorBoundary>
  )
}

export default App
