import React, { useState } from 'react'
import matchService from '../services/matchService'
import toast from '../utils/toast'

function MatchSubmission({ resumeIds = [], jobData = null, onMatchComplete, onMatchError }) {
  const [loading, setLoading] = useState(false)
  const [progress, setProgress] = useState(0)
  const [message, setMessage] = useState('')
  const [messageType, setMessageType] = useState('') // 'success', 'error', 'info'
  const [timeoutWarning, setTimeoutWarning] = useState(false)

  const TIMEOUT_DURATION = 60000 // 60 seconds
  const TIMEOUT_WARNING = 45000 // 45 seconds

  const showMessage = (text, type = 'info') => {
    setMessage(text)
    setMessageType(type)
    
    if (type === 'success' || type === 'error') {
      setTimeout(() => {
        setMessage('')
        setMessageType('')
      }, 5000)
    }
  }

  const canSubmit = () => {
    return resumeIds.length > 0 && jobData && jobData.description && jobData.description.length >= 50
  }

  const handleSubmit = async () => {
    if (!canSubmit()) {
      const errorMsg = 'Please upload at least one resume and provide a job description'
      showMessage(errorMsg, 'error')
      toast.error(errorMsg)
      return
    }

    setLoading(true)
    setProgress(0)
    setTimeoutWarning(false)
    setMessage('')
    
    const toastId = toast.loading(
      resumeIds.length === 1 
        ? 'Analyzing resume...' 
        : `Analyzing ${resumeIds.length} resumes...`
    )
    
    // Simulate progress
    const progressInterval = setInterval(() => {
      setProgress(prev => {
        if (prev >= 90) return prev
        return prev + 10
      })
    }, 1000)

    // Timeout warning
    const warningTimeout = setTimeout(() => {
      setTimeoutWarning(true)
      const warningMsg = 'Processing is taking longer than expected. Please wait...'
      showMessage(warningMsg, 'info')
      toast.warning(warningMsg)
    }, TIMEOUT_WARNING)

    // Actual timeout
    const timeoutId = setTimeout(() => {
      clearInterval(progressInterval)
      clearTimeout(warningTimeout)
      setLoading(false)
      setProgress(0)
      setTimeoutWarning(false)
      const timeoutMsg = 'Request timed out. Please try again with fewer resumes or check your connection.'
      showMessage(timeoutMsg, 'error')
      toast.update(toastId, 'error', timeoutMsg)
      
      if (onMatchError) {
        onMatchError(new Error('Request timeout'))
      }
    }, TIMEOUT_DURATION)

    try {
      let jobId = jobData.id
      
      // If job doesn't have an ID, create it first
      if (!jobId) {
        showMessage('Creating job description...', 'info')
        const jobService = (await import('../services/jobService')).default
        const jobResponse = await jobService.createJob({
          title: jobData.title || 'Untitled Job',
          company: jobData.company || '',
          description: jobData.description
        })
        jobId = jobResponse.id
        showMessage('Job created, starting match...', 'info')
      }
      
      let response
      
      if (resumeIds.length === 1) {
        response = await matchService.matchSingle(resumeIds[0], jobId)
      } else {
        response = await matchService.matchBatch(resumeIds, jobId)
      }

      clearTimeout(timeoutId)
      clearTimeout(warningTimeout)
      clearInterval(progressInterval)
      
      setProgress(100)
      setLoading(false)
      setTimeoutWarning(false)
      
      // Handle response structure - could be match_result or match_results
      const matchData = response.match_result || response.match_results || response
      const matchCount = Array.isArray(matchData) ? matchData.length : 1
      const successMsg = `Successfully matched ${matchCount} resume${matchCount > 1 ? 's' : ''}!`
      showMessage(successMsg, 'success')
      toast.update(toastId, 'success', successMsg)

      if (onMatchComplete) {
        // Pass the match data along with job ID
        onMatchComplete({
          matches: Array.isArray(matchData) ? matchData : [matchData],
          jobId: jobId
        })
      }

      // Reset progress after a short delay
      setTimeout(() => setProgress(0), 2000)

    } catch (error) {
      clearTimeout(timeoutId)
      clearTimeout(warningTimeout)
      clearInterval(progressInterval)
      
      setLoading(false)
      setProgress(0)
      setTimeoutWarning(false)

      const errorMessage = error.response?.data?.error?.message 
        || error.message 
        || 'Failed to process matching request'
      
      showMessage(errorMessage, 'error')
      toast.update(toastId, 'error', errorMessage)

      if (onMatchError) {
        onMatchError(error)
      }
    }
  }

  const getMessageStyles = () => {
    const baseStyles = 'p-4 rounded-lg flex items-start space-x-3 transition-all'
    
    switch (messageType) {
      case 'success':
        return `${baseStyles} bg-green-50 border border-green-200`
      case 'error':
        return `${baseStyles} bg-red-50 border border-red-200`
      case 'info':
        return `${baseStyles} bg-blue-50 border border-blue-200`
      default:
        return `${baseStyles} bg-gray-50 border border-gray-200`
    }
  }

  const getMessageIcon = () => {
    switch (messageType) {
      case 'success':
        return (
          <svg className="h-5 w-5 text-green-600 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
            <path
              fillRule="evenodd"
              d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
              clipRule="evenodd"
            />
          </svg>
        )
      case 'error':
        return (
          <svg className="h-5 w-5 text-red-600 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
            <path
              fillRule="evenodd"
              d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z"
              clipRule="evenodd"
            />
          </svg>
        )
      case 'info':
        return (
          <svg className="h-5 w-5 text-blue-600 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
            <path
              fillRule="evenodd"
              d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z"
              clipRule="evenodd"
            />
          </svg>
        )
      default:
        return null
    }
  }

  const getMessageTextColor = () => {
    switch (messageType) {
      case 'success':
        return 'text-green-800'
      case 'error':
        return 'text-red-800'
      case 'info':
        return 'text-blue-800'
      default:
        return 'text-gray-800'
    }
  }

  return (
    <div className="space-y-4">
      {message && (
        <div className={getMessageStyles()} role="alert" aria-live="polite" aria-atomic="true">
          {getMessageIcon()}
          <div className="flex-1">
            <p className={`text-sm font-medium ${getMessageTextColor()}`}>
              {message}
            </p>
          </div>
          <button
            onClick={() => {
              setMessage('')
              setMessageType('')
            }}
            className="text-gray-400 hover:text-gray-600"
            aria-label="Dismiss message"
          >
            <svg className="h-5 w-5" fill="currentColor" viewBox="0 0 20 20" aria-hidden="true">
              <path
                fillRule="evenodd"
                d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z"
                clipRule="evenodd"
              />
            </svg>
          </button>
        </div>
      )}

      <div className="bg-white border border-gray-200 rounded-lg p-6">
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-lg font-semibold text-gray-900">
                Ready to Match
              </h3>
              <p className="text-sm text-gray-600 mt-1">
                {resumeIds.length} resume{resumeIds.length !== 1 ? 's' : ''} selected
              </p>
            </div>
            
            {!canSubmit() && (
              <div className="text-sm text-orange-600 bg-orange-50 px-3 py-1 rounded">
                Missing requirements
              </div>
            )}
          </div>

          {loading && (
            <div className="space-y-2" role="status" aria-live="polite">
              <div className="flex items-center justify-between text-sm">
                <span className="text-gray-600">Processing...</span>
                <span className="text-gray-900 font-medium" aria-label={`Progress: ${progress} percent`}>{progress}%</span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2 overflow-hidden" role="progressbar" aria-valuenow={progress} aria-valuemin="0" aria-valuemax="100">
                <div
                  className="bg-primary-600 h-2 rounded-full transition-all duration-500 ease-out"
                  style={{ width: `${progress}%` }}
                />
              </div>
              
              {timeoutWarning && (
                <div className="flex items-center space-x-2 text-xs text-orange-600" role="alert">
                  <svg className="animate-spin h-4 w-4" fill="none" viewBox="0 0 24 24" aria-hidden="true">
                    <circle
                      className="opacity-25"
                      cx="12"
                      cy="12"
                      r="10"
                      stroke="currentColor"
                      strokeWidth="4"
                    />
                    <path
                      className="opacity-75"
                      fill="currentColor"
                      d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                    />
                  </svg>
                  <span>Still processing, please wait...</span>
                </div>
              )}
            </div>
          )}

          <button
            onClick={handleSubmit}
            disabled={!canSubmit() || loading}
            className={`w-full py-3 px-4 rounded-lg font-medium transition-all ${
              canSubmit() && !loading
                ? 'bg-primary-600 hover:bg-primary-700 text-white shadow-sm hover:shadow'
                : 'bg-gray-300 text-gray-500 cursor-not-allowed'
            }`}
            aria-label={`Start matching ${resumeIds.length} resume${resumeIds.length !== 1 ? 's' : ''}`}
            aria-disabled={!canSubmit() || loading}
          >
            {loading ? (
              <span className="flex items-center justify-center space-x-2">
                <svg className="animate-spin h-5 w-5" fill="none" viewBox="0 0 24 24" aria-hidden="true">
                  <circle
                    className="opacity-25"
                    cx="12"
                    cy="12"
                    r="10"
                    stroke="currentColor"
                    strokeWidth="4"
                  />
                  <path
                    className="opacity-75"
                    fill="currentColor"
                    d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                  />
                </svg>
                <span>Processing...</span>
              </span>
            ) : (
              `Start Matching ${resumeIds.length > 0 ? `(${resumeIds.length})` : ''}`
            )}
          </button>

          {!canSubmit() && (
            <div className="text-xs text-gray-500 space-y-1">
              <p>To start matching, you need:</p>
              <ul className="list-disc list-inside ml-2 space-y-1">
                {resumeIds.length === 0 && (
                  <li>At least one resume uploaded</li>
                )}
                {(!jobData || !jobData.description || jobData.description.length < 50) && (
                  <li>A job description (minimum 50 characters)</li>
                )}
              </ul>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default MatchSubmission
