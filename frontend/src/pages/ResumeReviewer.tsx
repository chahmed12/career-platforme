import { useState, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { CircularProgressbar, buildStyles } from 'react-circular-progressbar'
import 'react-circular-progressbar/dist/styles.css'
import { Upload, FileText, CheckCircle, XCircle, AlertTriangle, Lightbulb } from 'lucide-react'
import { reviewResume, ResumeReviewResponse } from '../api/client'

type State = 'idle' | 'uploading' | 'analyzing' | 'done' | 'error'

export default function ResumeReviewer() {
  const [state, setState] = useState<State>('idle')
  const [file, setFile] = useState<File | null>(null)
  const [jobRole, setJobRole] = useState('')
  const [result, setResult] = useState<ResumeReviewResponse | null>(null)
  const [error, setError] = useState('')

  const onDrop = useCallback((accepted: File[]) => {
    if (accepted.length > 0) {
      setFile(accepted[0])
      setState('idle')
    }
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'application/pdf': ['.pdf'], 'text/plain': ['.txt'] },
    maxFiles: 1,
  })

  const handleAnalyze = async () => {
    if (!file || !jobRole) return
    setState('uploading')
    setError('')
    try {
      setState('analyzing')
      const data = await reviewResume(file, jobRole)
      setResult(data)
      setState('done')
    } catch (e: any) {
      setError(e.message || 'Analysis failed')
      setState('error')
    }
  }

  return (
    <div className="max-w-5xl mx-auto">
      <h2 className="text-xl font-semibold mb-6">AI Resume Reviewer</h2>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="space-y-4">
          <div
            {...getRootProps()}
            className={`border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors ${
              isDragActive ? 'border-indigo-400 bg-indigo-400/10' : 'border-gray-600 hover:border-gray-400'
            }`}
          >
            <input {...getInputProps()} />
            <Upload className="mx-auto mb-3 text-gray-400" size={32} />
            {file ? (
              <div className="flex items-center justify-center gap-2 text-indigo-400">
                <FileText size={20} />
                <span>{file.name}</span>
              </div>
            ) : isDragActive ? (
              <p className="text-gray-300">Drop your resume here</p>
            ) : (
              <p className="text-gray-400">Drag & drop your resume (PDF/TXT)</p>
            )}
          </div>

          <input
            type="text"
            placeholder="Target job role (e.g. Software Engineer)"
            value={jobRole}
            onChange={(e) => setJobRole(e.target.value)}
            className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-2 text-gray-100 placeholder-gray-500 focus:outline-none focus:border-indigo-400"
          />

          <button
            onClick={handleAnalyze}
            disabled={!file || !jobRole || state === 'analyzing'}
            className="w-full bg-indigo-600 hover:bg-indigo-500 disabled:bg-gray-700 disabled:text-gray-500 text-white font-medium py-2 px-4 rounded-lg transition-colors"
          >
            {state === 'analyzing' ? 'Analyzing...' : 'Analyze Resume'}
          </button>

          {error && <p className="text-red-400 text-sm">{error}</p>}
        </div>

        <div>
          {state === 'done' && result && (
            <div className="space-y-4">
              <div className="flex items-center gap-6">
                <div className="w-24 h-24">
                  <CircularProgressbar
                    value={result.overall_score}
                    text={`${result.overall_score}%`}
                    styles={buildStyles({
                      textColor: '#e0e7ff',
                      pathColor: result.overall_score >= 70 ? '#22c55e' : result.overall_score >= 40 ? '#eab308' : '#ef4444',
                      trailColor: '#1f2937',
                    })}
                  />
                </div>
                <div>
                  <p className="text-lg font-semibold">Overall Score</p>
                  <span className={`inline-block mt-1 px-3 py-1 rounded-full text-sm font-medium ${
                    result.ats_score >= 70 ? 'bg-green-900 text-green-300' : result.ats_score >= 40 ? 'bg-yellow-900 text-yellow-300' : 'bg-red-900 text-red-300'
                  }`}>
                    ATS Score: {result.ats_score}
                  </span>
                </div>
              </div>

              <Section icon={<CheckCircle size={18} className="text-green-400" />} title="Strengths" items={result.strengths} />
              <Section icon={<XCircle size={18} className="text-red-400" />} title="Weaknesses" items={result.weaknesses} />
              <Section icon={<AlertTriangle size={18} className="text-yellow-400" />} title="Gaps" items={result.gaps} />
              <Section icon={<Lightbulb size={18} className="text-indigo-400" />} title="Improvement Suggestions" items={result.improvement_suggestions} />
            </div>
          )}

          {state === 'analyzing' && (
            <div className="flex items-center justify-center h-48 text-gray-400">
              <div className="animate-pulse">Analyzing your resume...</div>
            </div>
          )}

          {state === 'idle' && (
            <div className="flex items-center justify-center h-48 text-gray-500">
              Upload a resume and enter a job role to start
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

function Section({ icon, title, items }: { icon: React.ReactNode; title: string; items: string[] }) {
  const [open, setOpen] = useState(true)
  return (
    <div className="bg-gray-900 rounded-lg overflow-hidden">
      <button
        onClick={() => setOpen(!open)}
        className="flex items-center gap-2 w-full px-4 py-3 text-sm font-medium text-gray-300 hover:bg-gray-800 transition-colors"
      >
        {icon}
        <span>{title}</span>
        <span className="ml-auto text-gray-500">{open ? '−' : '+'}</span>
      </button>
      {open && (
        <ul className="px-4 pb-3 space-y-1">
          {items.map((item, i) => (
            <li key={i} className="text-sm text-gray-400">• {item}</li>
          ))}
        </ul>
      )}
    </div>
  )
}
