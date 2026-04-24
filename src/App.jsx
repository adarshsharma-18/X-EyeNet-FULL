import { Navigate, Route, Routes } from 'react-router-dom'
import Header from './components/Header'
import ExternalEyePage from './pages/ExternalEyePage'
import FundusPage from './pages/FundusPage'

export default function App() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-cyan-50">
      <Header />

      <main className="container mx-auto px-4 py-8 max-w-6xl">
        <Routes>
          <Route path="/" element={<Navigate to="/external-eye" replace />} />
          <Route path="/external-eye" element={<ExternalEyePage />} />
          <Route path="/fundus" element={<FundusPage />} />
        </Routes>
      </main>
    </div>
  )
}
