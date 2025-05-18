import { useState } from 'react'
import './App.css'
import AppLayout from './components/layout/AppLayout'
import CompanionMode from './pages/CompanionMode'

function App() {
  const [mode, setMode] = useState<'landing' | 'companion' | 'interview'>('companion')

  return (
    <AppLayout>
      {/* For now, we're only showing CompanionMode */}
      <CompanionMode />
    </AppLayout>
  )
}

export default App
