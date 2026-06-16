import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
})

export interface ResumeReviewResponse {
  session_id: string
  overall_score: number
  ats_score: number
  strengths: string[]
  weaknesses: string[]
  gaps: string[]
  improvement_suggestions: string[]
}

export interface InterviewStartResponse {
  session_id: string
  question_text: string
  audio_url: string | null
}

export interface InterviewSubmitResponse {
  next_question: string | null
  audio_url: string | null
  score: Record<string, number> | null
  feedback: string | null
  is_final: boolean
}

export interface InterviewFinalizeResponse {
  overall_score: number
  competency_scores: Record<string, number>
  narrative: string
  suggestions: string[]
}

export interface Job {
  title: string
  company_name: string
  description: string
  url: string
  candidate_required_location: string
  similarity_score: number
}

export interface JobMatcherResponse {
  session_id: string
  matched_jobs: Job[]
}

export interface FootprintResponse {
  professional_summary: string
  technical_strengths: string[]
  top_languages: string[]
  profile_improvements: string[]
}

export const reviewResume = async (file: File, jobRole: string) => {
  const form = new FormData()
  form.append('file', file)
  form.append('job_role', jobRole)
  const { data } = await api.post<ResumeReviewResponse>('/api/resume/review', form)
  return data
}

export const startInterview = async (userId: string, jobRole: string, numQuestions = 5) => {
  const { data } = await api.post<InterviewStartResponse>('/api/interviewer/start', {
    user_id: userId,
    job_role: jobRole,
    num_questions: numQuestions,
  })
  return data
}

export const submitAnswer = async (sessionId: string, answerText: string) => {
  const { data } = await api.post<InterviewSubmitResponse>('/api/interviewer/submit', {
    session_id: sessionId,
    answer_text: answerText,
  })
  return data
}

export const finalizeInterview = async (sessionId: string) => {
  const { data } = await api.post<InterviewFinalizeResponse>(`/api/interviewer/finalize/${sessionId}`)
  return data
}

export const matchJobs = async (resumeText: string, location = '') => {
  const { data } = await api.post<JobMatcherResponse>('/api/job-matcher/match', {
    resume_text: resumeText,
    location,
  })
  return data
}

export const analyzeFootprint = async (username: string) => {
  const { data } = await api.post<FootprintResponse>('/api/footprint/analyze', {
    username,
  })
  return data
}
