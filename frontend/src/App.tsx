import { Routes, Route, Navigate } from 'react-router-dom'
import TokenListView from './views/TokenListView'
import TokenDetailView from './views/TokenDetailView'

export default function App() {
  return (
    <div className="min-h-screen">
      <nav className="border-b border-gray-800 px-6 py-4">
        <a href="/tokens" className="text-xl font-bold text-indigo-400 tracking-tight">
          SAVR
        </a>
        <span className="ml-3 text-sm text-gray-500">Crypto Risk Analysis</span>
      </nav>
      <Routes>
        <Route path="/" element={<Navigate to="/tokens" replace />} />
        <Route path="/tokens" element={<TokenListView />} />
        <Route path="/tokens/:address" element={<TokenDetailView />} />
      </Routes>
    </div>
  )
}
