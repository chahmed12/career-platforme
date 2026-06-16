import { useState } from 'react'
import { Search, MapPin, ExternalLink } from 'lucide-react'
import { matchJobs, Job } from '../api/client'

export default function JobMatcher() {
  const [resumeText, setResumeText] = useState('')
  const [location, setLocation] = useState('')
  const [jobs, setJobs] = useState<Job[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleMatch = async () => {
    if (!resumeText.trim()) return
    setError('')
    setLoading(true)
    try {
      const data = await matchJobs(resumeText, location)
      setJobs(data.matched_jobs)
    } catch (e) {
      setError('Failed to search jobs. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const scoreColor = (score: number) => {
    if (score >= 0.7) return 'bg-green-900 text-green-300'
    if (score >= 0.4) return 'bg-yellow-900 text-yellow-300'
    return 'bg-red-900 text-red-300'
  }

  return (
    <div className="max-w-5xl mx-auto">
      <h2 className="text-xl font-semibold mb-6">Semantic Job Matcher</h2>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="space-y-4">
          <textarea
            placeholder="Paste your resume text here..."
            value={resumeText}
            onChange={(e) => setResumeText(e.target.value)}
            rows={12}
            className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-2 text-gray-100 placeholder-gray-500 focus:outline-none focus:border-indigo-400 resize-none"
          />
          <div className="flex gap-2">
            <div className="relative flex-1">
              <MapPin size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500" />
              <input
                type="text"
                placeholder="Location (optional)"
                value={location}
                onChange={(e) => setLocation(e.target.value)}
                className="w-full bg-gray-800 border border-gray-700 rounded-lg pl-9 pr-4 py-2 text-gray-100 placeholder-gray-500 focus:outline-none focus:border-indigo-400"
              />
            </div>
            <button
              onClick={handleMatch}
              disabled={!resumeText.trim() || loading}
              className="flex items-center gap-2 bg-indigo-600 hover:bg-indigo-500 disabled:bg-gray-700 disabled:text-gray-500 text-white font-medium py-2 px-4 rounded-lg transition-colors"
            >
              <Search size={18} />
              {loading ? 'Searching...' : 'Match Jobs'}
            </button>
          </div>
          {error && <p className="text-red-400 text-sm">{error}</p>}
        </div>

        <div className="space-y-3">
          {loading && (
            <div className="flex items-center justify-center h-48 text-gray-400">
              <div className="animate-pulse">Searching for jobs...</div>
            </div>
          )}
          {!loading && jobs.length === 0 && (
            <div className="flex items-center justify-center h-48 text-gray-500">
              Paste your resume and click "Match Jobs"
            </div>
          )}
          {jobs.map((job, i) => (
            <div key={i} className="bg-gray-900 rounded-lg p-4 hover:bg-gray-800 transition-colors">
              <div className="flex items-start justify-between">
                <div>
                  <h3 className="font-medium text-gray-100">{job.title}</h3>
                  <p className="text-sm text-gray-400">{job.company_name}</p>
                </div>
                <span className={`px-2 py-0.5 rounded text-xs font-medium ${scoreColor(job.similarity_score)}`}>
                  {Math.round(job.similarity_score * 100)}%
                </span>
              </div>
              {job.candidate_required_location && (
                <p className="text-sm text-gray-500 mt-1">{job.candidate_required_location}</p>
              )}
              <p className="text-xs text-gray-600 mt-1 line-clamp-2">{job.description?.slice(0, 200)}</p>
              {job.url && (
                <a
                  href={job.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1 text-sm text-indigo-400 hover:text-indigo-300 mt-2"
                >
                  <ExternalLink size={14} />
                  Apply
                </a>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
