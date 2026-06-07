import { useState } from 'react'
import ResumeReviewer from './pages/ResumeReviewer'
import Interviewer from './pages/Interviewer'
import JobMatcher from './pages/JobMatcher'
import DigitalFootprint from './pages/DigitalFootprint'

type Tab = 'resume' | 'interview' | 'jobs' | 'footprint'

const tabs: { key: Tab; label: string }[] = [
  { key: 'resume', label: 'Resume Reviewer' },
  { key: 'interview', label: 'AI Interviewer' },
  { key: 'jobs', label: 'Job Matcher' },
  { key: 'footprint', label: 'Digital Footprint' },
]

export default function App() {
  const [activeTab, setActiveTab] = useState<Tab>('resume')

  return (
    <div className="min-h-screen bg-gray-950 text-gray-100">
      <header className="border-b border-gray-800 px-6 py-4">
        <h1 className="text-2xl font-bold text-indigo-400">AI Career Platform</h1>
      </header>

      <nav className="flex border-b border-gray-800 px-6">
        {tabs.map((t) => (
          <button
            key={t.key}
            onClick={() => setActiveTab(t.key)}
            className={`px-4 py-3 text-sm font-medium border-b-2 transition-colors ${
              activeTab === t.key
                ? 'border-indigo-400 text-indigo-400'
                : 'border-transparent text-gray-400 hover:text-gray-200'
            }`}
          >
            {t.label}
          </button>
        ))}
      </nav>

      <main className="p-6">
        {activeTab === 'resume' && <ResumeReviewer />}
        {activeTab === 'interview' && <Interviewer />}
        {activeTab === 'jobs' && <JobMatcher />}
        {activeTab === 'footprint' && <DigitalFootprint />}
      </main>
    </div>
  )
}
