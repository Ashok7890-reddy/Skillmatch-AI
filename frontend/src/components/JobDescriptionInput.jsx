import React, { useState, useEffect } from 'react'
import jobService from '../services/jobService'
import FormInput from './ui/FormInput'
import FormTextarea from './ui/FormTextarea'
import FormSelect from './ui/FormSelect'

function JobDescriptionInput({ onJobSelected, initialValue = '' }) {
  const [mode, setMode] = useState('new') // 'new' or 'existing'
  const [jobDescription, setJobDescription] = useState(initialValue)
  const [jobTitle, setJobTitle] = useState('')
  const [company, setCompany] = useState('')
  const [savedJobs, setSavedJobs] = useState([])
  const [selectedJobId, setSelectedJobId] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [charCount, setCharCount] = useState(0)
  
  const MIN_CHARS = 50
  const MAX_CHARS = 10000

  useEffect(() => {
    setCharCount(jobDescription.length)
  }, [jobDescription])

  useEffect(() => {
    if (mode === 'existing') {
      loadSavedJobs()
    }
  }, [mode])

  const loadSavedJobs = async () => {
    setLoading(true)
    setError('')
    try {
      const response = await jobService.listJobs()
      setSavedJobs(response.data.jobs || response.data || [])
    } catch (err) {
      setError('Failed to load saved jobs')
      console.error('Error loading jobs:', err)
    } finally {
      setLoading(false)
    }
  }

  const handleJobSelect = async (jobId) => {
    setSelectedJobId(jobId)
    setError('')
    
    if (!jobId) {
      setJobDescription('')
      setJobTitle('')
      setCompany('')
      return
    }

    try {
      const response = await jobService.getJob(jobId)
      const job = response.data
      setJobDescription(job.description || job.raw_text || '')
      setJobTitle(job.title || '')
      setCompany(job.company || '')
      
      if (onJobSelected) {
        onJobSelected({
          id: job.id,
          title: job.title,
          company: job.company,
          description: job.description || job.raw_text
        })
      }
    } catch (err) {
      setError('Failed to load job details')
      console.error('Error loading job:', err)
    }
  }

  const handleDescriptionChange = (e) => {
    const value = e.target.value
    if (value.length <= MAX_CHARS) {
      setJobDescription(value)
      if (mode === 'new' && onJobSelected) {
        onJobSelected({
          title: jobTitle,
          company: company,
          description: value
        })
      }
    }
  }

  const handleTitleChange = (e) => {
    setJobTitle(e.target.value)
  }

  const handleCompanyChange = (e) => {
    setCompany(e.target.value)
  }

  const isValid = () => {
    return jobDescription.length >= MIN_CHARS && jobDescription.length <= MAX_CHARS
  }

  const getCharCountColor = () => {
    if (charCount < MIN_CHARS) return 'text-red-600'
    if (charCount > MAX_CHARS * 0.9) return 'text-orange-600'
    return 'text-gray-600'
  }

  return (
    <div className="space-y-4">
      <div className="flex space-x-4 border-b border-gray-200" role="tablist" aria-label="Job description input mode">
        <button
          onClick={() => setMode('new')}
          role="tab"
          aria-selected={mode === 'new'}
          aria-controls="job-description-panel"
          className={`px-4 py-2 font-medium transition-colors ${
            mode === 'new'
              ? 'text-primary-600 border-b-2 border-primary-600'
              : 'text-gray-600 hover:text-gray-800'
          }`}
        >
          New Job Description
        </button>
        <button
          onClick={() => setMode('existing')}
          role="tab"
          aria-selected={mode === 'existing'}
          aria-controls="job-description-panel"
          className={`px-4 py-2 font-medium transition-colors ${
            mode === 'existing'
              ? 'text-primary-600 border-b-2 border-primary-600'
              : 'text-gray-600 hover:text-gray-800'
          }`}
        >
          Select Saved Job
        </button>
      </div>

      {error && (
        <div className="p-3 bg-red-50 border border-red-200 rounded-lg text-sm text-red-600" role="alert" aria-live="polite">
          {error}
        </div>
      )}

      {mode === 'existing' && (
        <div className="space-y-3">
          {loading ? (
            <div className="text-center py-4 text-gray-500">
              Loading saved jobs...
            </div>
          ) : (
            <>
              <label htmlFor="saved-job-select" className="block text-sm font-medium text-gray-700">
                Select a Job
              </label>
              <select
                id="saved-job-select"
                value={selectedJobId}
                onChange={(e) => handleJobSelect(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                aria-label="Select a saved job description"
              >
                <option value="">-- Choose a saved job --</option>
                {savedJobs.map(job => (
                  <option key={job.id} value={job.id}>
                    {job.title} {job.company ? `- ${job.company}` : ''}
                  </option>
                ))}
              </select>
              
              {savedJobs.length === 0 && !loading && (
                <p className="text-sm text-gray-500 italic">
                  No saved jobs found. Create a new job description or save one from the Jobs page.
                </p>
              )}
            </>
          )}
        </div>
      )}

      {mode === 'new' && (
        <div className="space-y-4">
          <div>
            <label htmlFor="job-title-input" className="block text-sm font-medium text-gray-700 mb-1">
              Job Title
            </label>
            <input
              id="job-title-input"
              type="text"
              value={jobTitle}
              onChange={handleTitleChange}
              placeholder="e.g., Senior Software Engineer"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              aria-label="Job title"
            />
          </div>

          <div>
            <label htmlFor="company-input" className="block text-sm font-medium text-gray-700 mb-1">
              Company (Optional)
            </label>
            <input
              id="company-input"
              type="text"
              value={company}
              onChange={handleCompanyChange}
              placeholder="e.g., Tech Corp"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              aria-label="Company name"
            />
          </div>
        </div>
      )}

      <div className="space-y-2" id="job-description-panel" role="tabpanel">
        <div className="flex justify-between items-center">
          <label htmlFor="job-description-textarea" className="block text-sm font-medium text-gray-700">
            Job Description
          </label>
          <span className={`text-xs ${getCharCountColor()}`} aria-live="polite" aria-atomic="true">
            {charCount} / {MAX_CHARS} characters
            {charCount < MIN_CHARS && ` (minimum ${MIN_CHARS})`}
          </span>
        </div>
        
        <textarea
          id="job-description-textarea"
          value={jobDescription}
          onChange={handleDescriptionChange}
          placeholder="Paste or type the job description here. Include responsibilities, requirements, and desired skills..."
          rows={12}
          className={`w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent resize-y ${
            charCount > 0 && !isValid()
              ? 'border-red-300 focus:ring-red-500'
              : 'border-gray-300'
          }`}
          disabled={mode === 'existing' && !selectedJobId}
          aria-label="Job description text"
          aria-invalid={charCount > 0 && !isValid()}
          aria-describedby={charCount > 0 && charCount < MIN_CHARS ? 'char-count-error' : undefined}
        />
        
        {charCount > 0 && charCount < MIN_CHARS && (
          <p id="char-count-error" className="text-xs text-red-600" role="alert">
            Please enter at least {MIN_CHARS - charCount} more characters
          </p>
        )}
        
        {charCount > MAX_CHARS * 0.9 && charCount <= MAX_CHARS && (
          <p className="text-xs text-orange-600">
            Approaching character limit
          </p>
        )}
      </div>

      {mode === 'new' && jobDescription && (
        <div className="flex items-start space-x-2 p-3 bg-blue-50 rounded-lg">
          <svg
            className="h-5 w-5 text-blue-600 flex-shrink-0 mt-0.5"
            fill="currentColor"
            viewBox="0 0 20 20"
          >
            <path
              fillRule="evenodd"
              d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z"
              clipRule="evenodd"
            />
          </svg>
          <p className="text-sm text-blue-800">
            This job description will be used for matching. You can save it for future use after matching.
          </p>
        </div>
      )}
    </div>
  )
}

export default JobDescriptionInput
