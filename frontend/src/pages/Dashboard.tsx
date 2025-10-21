import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../services/api'
import { useAuth } from '../contexts/AuthContext'

interface Scenario {
  id: string
  title: string
  threat_score: number
  impact: number
  probability: number
  attack_type: string
}

const Dashboard = () => {
  const { user, logout } = useAuth()
  const [scenarios, setScenarios] = useState<Scenario[]>([])
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    fetchScenarios()
  }, [])

  const fetchScenarios = async () => {
    try {
      const response = await api.get('/scenarios/')
      setScenarios(response.data.slice(0, 3))
    } catch (error) {
      console.error('Error fetching scenarios:', error)
    } finally {
      setIsLoading(false)
    }
  }

  const getThreatColor = (score: number) => {
    if (score >= 80) return 'text-red-600'
    if (score >= 60) return 'text-yellow-600'
    return 'text-green-600'
  }

  const getThreatEmoji = (score: number) => {
    if (score >= 80) return '🔴'
    if (score >= 60) return '🟡'
    return '🟢'
  }

  const maxThreatScore = scenarios.length > 0 ? Math.max(...scenarios.map((s) => s.threat_score)) : 0

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 flex justify-between items-center">
          <h1 className="text-2xl font-bold text-gray-900">Synthetic Competitor</h1>
          <div className="flex items-center gap-4">
            <span className="text-sm text-gray-600">{user?.email}</span>
            <button
              onClick={logout}
              className="text-sm text-gray-600 hover:text-gray-900"
            >
              Logout
            </button>
          </div>
        </div>
      </header>

      {/* Navigation */}
      <nav className="bg-white border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex space-x-8">
            <Link
              to="/dashboard"
              className="border-b-2 border-primary-600 py-4 px-1 text-sm font-medium text-primary-600"
            >
              Dashboard
            </Link>
            <Link
              to="/reports"
              className="border-b-2 border-transparent py-4 px-1 text-sm font-medium text-gray-500 hover:text-gray-700 hover:border-gray-300"
            >
              Reports
            </Link>
            <Link
              to="/competitor"
              className="border-b-2 border-transparent py-4 px-1 text-sm font-medium text-gray-500 hover:text-gray-700 hover:border-gray-300"
            >
              Competitor Profile
            </Link>
            <Link
              to="/settings/data-sources"
              className="border-b-2 border-transparent py-4 px-1 text-sm font-medium text-gray-500 hover:text-gray-700 hover:border-gray-300"
            >
              Settings
            </Link>
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Threat Score Card */}
        <div className="bg-white rounded-lg shadow p-6 mb-8">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">This Week's Threat Score</h2>
          <div className="text-center">
            <div className={`text-6xl font-bold ${getThreatColor(maxThreatScore)}`}>
              {maxThreatScore}/100
            </div>
            <p className="text-sm text-gray-600 mt-2">Maximum threat level detected</p>
          </div>
        </div>

        {/* Top Scenarios */}
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-6">Top 3 Threat Scenarios</h2>

          {isLoading ? (
            <div className="text-center py-8 text-gray-600">Loading scenarios...</div>
          ) : scenarios.length === 0 ? (
            <div className="text-center py-8 text-gray-600">
              No scenarios available yet. Connect your data sources to get started.
            </div>
          ) : (
            <div className="space-y-4">
              {scenarios.map((scenario) => (
                <div
                  key={scenario.id}
                  className="border rounded-lg p-4 hover:border-primary-500 transition-colors"
                >
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <div className="flex items-center gap-2 mb-2">
                        <span className="text-2xl">{getThreatEmoji(scenario.threat_score)}</span>
                        <h3 className="font-semibold text-gray-900">{scenario.title}</h3>
                      </div>
                      <div className="flex items-center gap-4 text-sm text-gray-600">
                        <span>
                          Threat Score: <span className={`font-semibold ${getThreatColor(scenario.threat_score)}`}>
                            {scenario.threat_score}
                          </span>
                        </span>
                        <span>Impact: {scenario.impact}</span>
                        <span>Probability: {scenario.probability}%</span>
                      </div>
                    </div>
                    <Link
                      to={`/scenarios/${scenario.id}`}
                      className="ml-4 px-4 py-2 text-sm font-medium text-primary-600 hover:text-primary-700 border border-primary-600 rounded-md hover:bg-primary-50"
                    >
                      View Details
                    </Link>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </main>
    </div>
  )
}

export default Dashboard
