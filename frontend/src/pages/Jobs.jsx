import React, { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useJobs } from '../hooks/useJobs'
import { useMatches } from '../hooks/useMatches'
import JobList from '../components/JobList'
import JobForm from '../components/JobForm'
import JobDetail from '../components/JobDetail'

function Jobs() {
  const { jobId } = useParams()
  const navigate = useNavigate()
  const { jobs, loading, fetchJobs, createJob, updateJob, deleteJob, getJob } = useJobs()
  const { matches, fetchMatchesByJob } = useMatches()
  const [currentJob, setCurrentJob] = useState(null)
  const [jobMatches, setJobMatches] = useState([])
  const [view, setView] = useState('list') // 'list', 'detail', 'new', 'edit'

  // Determine view based on URL
  useEffect(() => {
    if (jobId === 'new') {
      setView('new')
      setCurrentJob(null)
    } else if (jobId) {
      setView('detail')
      loadJobDetail(jobId)
    } else {
      setView('list')
      setCurrentJob(null)
    }
  }, [jobId])

  // Load jobs on mount
  useEffect(() => {
    if (view === 'list') {
      fetchJobs()
    }
  }, [view])

  const loadJobDetail = async (id) => {
    try {
      const job = await getJob(id)
      setCurrentJob(job)
      
      // Load matches for this job
      try {
        const jobMatchResults = await fetchMatchesByJob(id)
        setJobMatches(jobMatchResults || [])
      } catch (error) {
        console.error('Error loading matches:', error)
        setJobMatches([])
      }
    } catch (error) {
      console.error('Error loading job:', error)
      setCurrentJob(null)
    }
  }

  const handleCreateJob = async (jobData) => {
    await createJob(jobData)
    // Navigation handled by JobForm component
  }

  const handleUpdateJob = async (jobData) => {
    if (currentJob) {
      await updateJob(currentJob.id, jobData)
      // Navigation handled by JobForm component
    }
  }

  const handleDeleteJob = async (id) => {
    await deleteJob(id)
    navigate('/jobs')
  }

  const handleEditJob = (id) => {
    navigate(`/jobs/${id}/edit`)
    setView('edit')
  }

  // Handle edit mode
  useEffect(() => {
    const path = window.location.pathname
    if (path.includes('/edit') && jobId && jobId !== 'new') {
      setView('edit')
      if (!currentJob || currentJob.id !== jobId) {
        loadJobDetail(jobId)
      }
    }
  }, [window.location.pathname, jobId])

  return (
    <div className="container mx-auto px-4 py-8">
      {view === 'list' && (
        <>
          <div className="mb-6">
            <h2 className="text-2xl font-bold text-gray-900">Job Management</h2>
            <p className="text-gray-600 mt-1">Create, view, and manage job descriptions.</p>
          </div>
          <JobList 
            jobs={jobs} 
            loading={loading} 
            onDelete={handleDeleteJob}
          />
        </>
      )}

      {view === 'new' && (
        <>
          <div className="mb-6">
            <button
              onClick={() => navigate('/jobs')}
              className="flex items-center text-gray-600 hover:text-gray-900 mb-4"
            >
              <svg className="w-5 h-5 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
              </svg>
              Back to Jobs
            </button>
          </div>
          <JobForm 
            onSubmit={handleCreateJob}
            loading={loading}
          />
        </>
      )}

      {view === 'edit' && currentJob && (
        <>
          <div className="mb-6">
            <button
              onClick={() => navigate(`/jobs/${currentJob.id}`)}
              className="flex items-center text-gray-600 hover:text-gray-900 mb-4"
            >
              <svg className="w-5 h-5 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
              </svg>
              Back to Job Details
            </button>
          </div>
          <JobForm 
            job={currentJob}
            onSubmit={handleUpdateJob}
            loading={loading}
          />
        </>
      )}

      {view === 'detail' && (
        <>
          <div className="mb-6">
            <button
              onClick={() => navigate('/jobs')}
              className="flex items-center text-gray-600 hover:text-gray-900"
            >
              <svg className="w-5 h-5 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
              </svg>
              Back to Jobs
            </button>
          </div>
          <JobDetail 
            job={currentJob}
            matches={jobMatches}
            loading={loading}
            onEdit={handleEditJob}
            onDelete={handleDeleteJob}
          />
        </>
      )}
    </div>
  )
}

export default Jobs
