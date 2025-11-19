import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import ResumeUpload from '../components/ResumeUpload'
import JobDescriptionInput from '../components/JobDescriptionInput'
import MatchSubmission from '../components/MatchSubmission'

function Upload() {
  const navigate = useNavigate()
  const [uploadedResumes, setUploadedResumes] = useState([])
  const [jobData, setJobData] = useState(null)

  const handleResumeUpload = (resumes) => {
    const resumeIds = resumes.map(r => r.id)
    setUploadedResumes(prev => [...prev, ...resumeIds])
  }

  const handleJobSelected = (job) => {
    setJobData(job)
  }

  const handleMatchComplete = (results) => {
    // Navigate to results page with match data
    navigate('/results', { state: { matchResults: results, jobData } })
  }

  const handleMatchError = (error) => {
    console.error('Match error:', error)
  }

  return (
    <div className="container-custom py-4 sm:py-6 lg:py-8 max-w-7xl">
      <div className="mb-6 sm:mb-8">
        <h2 className="text-2xl sm:text-3xl font-bold text-gray-900 mb-2">
          Upload & Match
        </h2>
        <p className="text-sm sm:text-base text-gray-600">
          Upload resumes and provide a job description to find the best matching candidates.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 sm:gap-8">
        {/* Left Column - Resume Upload */}
        <div className="space-y-6">
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <h3 className="text-xl font-semibold text-gray-900 mb-4">
              1. Upload Resumes
            </h3>
            <ResumeUpload onUploadComplete={handleResumeUpload} />
          </div>
        </div>

        {/* Right Column - Job Description & Matching */}
        <div className="space-y-6">
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <h3 className="text-xl font-semibold text-gray-900 mb-4">
              2. Job Description
            </h3>
            <JobDescriptionInput onJobSelected={handleJobSelected} />
          </div>

          <div>
            <h3 className="text-xl font-semibold text-gray-900 mb-4">
              3. Start Matching
            </h3>
            <MatchSubmission
              resumeIds={uploadedResumes}
              jobData={jobData}
              onMatchComplete={handleMatchComplete}
              onMatchError={handleMatchError}
            />
          </div>
        </div>
      </div>

      {/* Info Section */}
      <div className="mt-6 sm:mt-8 bg-blue-50 border border-blue-200 rounded-lg p-4 sm:p-6">
        <h4 className="font-semibold text-blue-900 mb-2 text-sm sm:text-base">How it works</h4>
        <ol className="list-decimal list-inside space-y-2 text-xs sm:text-sm text-blue-800">
          <li>Upload one or more resumes in PDF, TXT, or DOCX format</li>
          <li>Enter a new job description or select from your saved jobs</li>
          <li>Click "Start Matching" to analyze and rank candidates</li>
          <li>Review detailed match results including skills analysis and recommendations</li>
        </ol>
      </div>
    </div>
  )
}

export default Upload
