import { useState, useEffect } from 'react'
import { checkHealth } from '../services/api'

export default function Header() {
  const [apiStatus, setApiStatus] = useState('checking')

  useEffect(() => {
    const checkAPI = async () => {
      const health = await checkHealth()
      setApiStatus(health ? 'online' : 'offline')
    }

    checkAPI()
    const interval = setInterval(checkAPI, 30000)
    return () => clearInterval(interval)
  }, [])

  return (
    <header className="bg-white border-b border-gray-200 sticky top-0 z-50 shadow-sm">
      <div className="container mx-auto px-4 py-6 max-w-6xl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-gradient-to-br from-cyan-600 to-cyan-700 rounded-lg flex items-center justify-center text-white font-bold text-lg">
              X
            </div>
            <div>
              <h1 className="text-2xl font-bold text-gray-900">X-EyeNet</h1>
              <p className="text-sm text-gray-600">
                Diabetic Retinopathy Screening System
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <div
              className={`w-3 h-3 rounded-full ${
                apiStatus === 'online' ? 'bg-green-500' : 'bg-red-500'
              }`}
            />
            <span className="text-sm font-medium text-gray-700">
              {apiStatus === 'online'
                ? 'API Online'
                : apiStatus === 'offline'
                  ? 'API Offline'
                  : 'Checking...'}
            </span>
          </div>
        </div>
      </div>
    </header>
  )
}
