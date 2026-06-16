import { useState, useRef, useEffect } from 'react'
import { Mic, MicOff, Send, Loader2 } from 'lucide-react'
import { RadialBarChart, RadialBar, Legend, ResponsiveContainer } from 'recharts'
import { startInterview, submitAnswer, finalizeInterview, InterviewFinalizeResponse } from '../api/client'

interface Message {
  role: 'user' | 'assistant'
  content: string
}

export default function Interviewer() {
  const [sessionId, setSessionId] = useState<string | null>(null)
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [jobRole, setJobRole] = useState('')
  const [userId, setUserId] = useState('user1')
  const [isRecording, setIsRecording] = useState(false)
  const [isLoading, setIsLoading] = useState(false)
  const [isFinal, setIsFinal] = useState(false)
  const [report, setReport] = useState<InterviewFinalizeResponse | null>(null)
  const [scores, setScores] = useState<Record<string, number>>({})
  const [error, setError] = useState('')
  const messagesEndRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const handleStart = async () => {
    if (!jobRole) return
    setIsLoading(true)
    try {
      const data = await startInterview(userId, jobRole)
      setSessionId(data.session_id)
      setMessages([{ role: 'assistant', content: data.question_text }])
    } catch (e) {
      setError('Failed to start interview. Please check your connection and try again.')
    } finally {
      setIsLoading(false)
    }
  }

  const handleSubmit = async () => {
    if (!input.trim() || !sessionId) return
    const userMsg = input.trim()
    setInput('')
    setMessages((prev) => [...prev, { role: 'user', content: userMsg }])
    setIsLoading(true)
    try {
      const data = await submitAnswer(sessionId, userMsg)
      if (data.score) {
        setScores((prev) => ({ ...prev, ...data.score }))
      }
      if (data.is_final) {
        setIsFinal(true)
        const reportData = await finalizeInterview(sessionId)
        setReport(reportData)
      } else if (data.next_question) {
        setMessages((prev) => [...prev, { role: 'assistant', content: data.next_question }])
      }
    } catch (e) {
      setError('Failed to submit answer. Please try again.')
    } finally {
      setIsLoading(false)
    }
  }

  const chartData = Object.entries(scores).map(([key, value]) => ({
    name: key.replace('_', ' '),
    value,
    fill: key === 'technical' ? '#6366f1' : key === 'communication' ? '#22c55e' : key === 'problem_solving' ? '#eab308' : '#ec4899',
  }))

  if (!sessionId) {
    return (
      <div className="max-w-xl mx-auto mt-12 text-center">
        <h2 className="text-xl font-semibold mb-6">AI Interviewer</h2>
        <div className="bg-gray-900 rounded-lg p-6 space-y-4">
          <input
            type="text"
            placeholder="Your name"
            value={userId}
            onChange={(e) => setUserId(e.target.value)}
            className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-2 text-gray-100 placeholder-gray-500 focus:outline-none focus:border-indigo-400"
          />
          <input
            type="text"
            placeholder="Job role (e.g. Software Engineer)"
            value={jobRole}
            onChange={(e) => setJobRole(e.target.value)}
            className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-2 text-gray-100 placeholder-gray-500 focus:outline-none focus:border-indigo-400"
          />
          <button
            onClick={handleStart}
            disabled={!jobRole || isLoading}
            className="w-full bg-indigo-600 hover:bg-indigo-500 disabled:bg-gray-700 disabled:text-gray-500 text-white font-medium py-2 px-4 rounded-lg transition-colors"
          >
            {isLoading ? 'Starting...' : 'Start Interview'}
          </button>
          {error && <p className="text-red-400 text-sm mt-2">{error}</p>}
        </div>
      </div>
    )
  }

  return (
    <div className="max-w-5xl mx-auto">
      <h2 className="text-xl font-semibold mb-6">AI Interviewer — {jobRole}</h2>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-4">
          <div className="bg-gray-900 rounded-lg p-4 h-96 overflow-y-auto space-y-3">
            {messages.map((msg, i) => (
              <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                <div
                  className={`max-w-[80%] rounded-lg px-4 py-2 text-sm ${
                    msg.role === 'user'
                      ? 'bg-indigo-600 text-white'
                      : 'bg-gray-800 text-gray-200'
                  }`}
                >
                  {msg.content}
                </div>
              </div>
            ))}
            {isLoading && (
              <div className="flex justify-start">
                <div className="bg-gray-800 rounded-lg px-4 py-2">
                  <Loader2 className="animate-spin text-gray-400" size={18} />
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {!isFinal && (
            <div className="flex gap-2">
              <button
                onClick={() => setIsRecording(!isRecording)}
                className={`p-2 rounded-lg transition-colors ${
                  isRecording ? 'bg-red-600 text-white' : 'bg-gray-800 text-gray-400 hover:text-gray-200'
                }`}
              >
                {isRecording ? <MicOff size={20} /> : <Mic size={20} />}
              </button>
              <input
                type="text"
                placeholder="Type your answer..."
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && handleSubmit()}
                className="flex-1 bg-gray-800 border border-gray-700 rounded-lg px-4 py-2 text-gray-100 placeholder-gray-500 focus:outline-none focus:border-indigo-400"
              />
              <button
                onClick={handleSubmit}
                disabled={!input.trim() || isLoading}
                className="bg-indigo-600 hover:bg-indigo-500 disabled:bg-gray-700 disabled:text-gray-500 text-white p-2 rounded-lg transition-colors"
              >
                <Send size={20} />
              </button>
            </div>
          )}

          {isFinal && report && (
            <div className="bg-gray-900 rounded-lg p-4 space-y-3">
              <h3 className="text-lg font-semibold text-indigo-400">Interview Report</h3>
              <p className="text-2xl font-bold">Overall: {report.overall_score}%</p>
              <p className="text-gray-300">{report.narrative}</p>
              <div>
                <p className="text-sm font-medium text-gray-400 mb-1">Suggestions:</p>
                <ul className="text-sm text-gray-400 space-y-1">
                  {report.suggestions.map((s, i) => (
                    <li key={i}>• {s}</li>
                  ))}
                </ul>
              </div>
            </div>
          )}
        </div>

        <div className="space-y-4">
          <div className="bg-gray-900 rounded-lg p-4">
            <h3 className="text-sm font-medium text-gray-400 mb-3">Real-time Scores</h3>
            <ResponsiveContainer width="100%" height={250}>
              <RadialBarChart data={chartData} startAngle={180} endAngle={0} innerRadius="20%" outerRadius="80%">
                <RadialBar dataKey="value" cornerRadius={10} />
                <Legend />
              </RadialBarChart>
            </ResponsiveContainer>
          </div>
          <div className="bg-gray-900 rounded-lg p-4">
            <p className="text-sm text-gray-400">Questions answered: {messages.filter((m) => m.role === 'user').length}</p>
          </div>
        </div>
      </div>
    </div>
  )
}
