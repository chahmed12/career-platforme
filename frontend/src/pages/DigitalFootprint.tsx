import { useState } from 'react'
import { Github, BarChart3, Lightbulb, Star, Code, ExternalLink } from 'lucide-react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts'
import { analyzeFootprint, FootprintResponse } from '../api/client'

export default function DigitalFootprint() {
  const [username, setUsername] = useState('')
  const [result, setResult] = useState<FootprintResponse | null>(null)
  const [loading, setLoading] = useState(false)

  const handleAnalyze = async () => {
    if (!username.trim()) return
    setLoading(true)
    try {
      const data = await analyzeFootprint(username)
      setResult(data)
    } catch (e) {
      console.error(e)
    } finally {
      setLoading(false)
    }
  }

  const langData = (result?.top_languages || []).map((lang, i) => ({
    name: lang,
    value: Math.max(100 - i * 15, 10),
  }))

  return (
    <div className="max-w-5xl mx-auto">
      <h2 className="text-xl font-semibold mb-6">Digital Footprint Generator</h2>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="space-y-4">
          <div className="flex gap-2">
            <div className="relative flex-1">
              <Github size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500" />
              <input
                type="text"
                placeholder="GitHub username"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && handleAnalyze()}
                className="w-full bg-gray-800 border border-gray-700 rounded-lg pl-9 pr-4 py-2 text-gray-100 placeholder-gray-500 focus:outline-none focus:border-indigo-400"
              />
            </div>
            <button
              onClick={handleAnalyze}
              disabled={!username.trim() || loading}
              className="bg-indigo-600 hover:bg-indigo-500 disabled:bg-gray-700 disabled:text-gray-500 text-white font-medium py-2 px-4 rounded-lg transition-colors"
            >
              {loading ? 'Analyzing...' : 'Analyze'}
            </button>
          </div>

          <div className="bg-gray-900 rounded-lg p-4">
            <h3 className="text-sm font-medium text-gray-400 mb-3 flex items-center gap-2">
              <BarChart3 size={16} />
              Top Languages
            </h3>
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={langData} layout="vertical">
                <XAxis type="number" hide />
                <YAxis type="category" dataKey="name" tick={{ fill: '#9ca3af', fontSize: 12 }} width={100} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#1f2937', border: 'none', borderRadius: '8px' }}
                  labelStyle={{ color: '#e5e7eb' }}
                />
                <Bar dataKey="value" fill="#6366f1" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="space-y-4">
          {loading && (
            <div className="flex items-center justify-center h-48 text-gray-400">
              <div className="animate-pulse">Fetching GitHub data...</div>
            </div>
          )}

          {result && !loading && (
            <>
              <div className="bg-gray-900 rounded-lg p-4">
                <h3 className="text-sm font-medium text-gray-400 mb-2">Professional Summary</h3>
                <p className="text-gray-200 text-sm">{result.professional_summary}</p>
              </div>

              <div className="bg-gray-900 rounded-lg p-4">
                <h3 className="text-sm font-medium text-gray-400 mb-2 flex items-center gap-2">
                  <Star size={16} />
                  Technical Strengths
                </h3>
                <div className="flex flex-wrap gap-2">
                  {result.technical_strengths.map((s, i) => (
                    <span key={i} className="bg-indigo-900/50 text-indigo-300 px-2 py-0.5 rounded text-xs">
                      {s}
                    </span>
                  ))}
                </div>
              </div>

              <div className="bg-gray-900 rounded-lg p-4">
                <h3 className="text-sm font-medium text-gray-400 mb-2 flex items-center gap-2">
                  <Lightbulb size={16} />
                  Profile Improvements
                </h3>
                <ul className="text-sm text-gray-400 space-y-1">
                  {result.profile_improvements.map((imp, i) => (
                    <li key={i}>• {imp}</li>
                  ))}
                </ul>
              </div>
            </>
          )}

          {!result && !loading && (
            <div className="flex items-center justify-center h-48 text-gray-500">
              Enter a GitHub username to analyze
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
