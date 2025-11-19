import React, { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import CandidateList from '../components/CandidateList'
import ExportDropdown from '../components/ExportDropdown'
import { useMatches } from '../hooks/useMatches'
import exportService from '../services/exportService'

function Results() {
  const [searchParams] = useSearchParams()
  const jobId = searchParams.get('jobId')
  const { matches, loading, fetchMatchesByJob } = useMatches()
  const [error, setError] = useState(null)

  useEffect(() => {
    const loadMatches = async () => {
      if (jobId) {
        try {
          setError(null)
          await fetchMatchesByJob(jobId)
        } catch (err) {
          setError(err.message || 'Failed to load match results')
        }
      }
    }

    loadMatches()
  }, [jobId, fetchMatchesByJob])

  const handleExportPDF = async () => {
    if (!jobId || matches.length === 0) {
      throw new Error('No match results to export')
    }

    const matchIds = matches.map(match => match.id)
    const response = await exportService.exportMatchesPDF({ 
      job_id: jobId, 
      match_ids: matchIds 
    })
    
    const filename = `match-results-${jobId}-${new Date().toISOString().split('T')[0]}.pdf`
    exportService.downloadFile(response.data, filename)
  }

  const handleExportCSV = async () => {
    if (!jobId || matches.length === 0) {
      throw new Error('No match results to export')
    }

    const matchIds = matches.map(match => match.id)
    const response = await exportService.exportMatchesCSV({ 
      job_id: jobId, 
      match_ids: matchIds 
    })
    
    const filename = `match-results-${jobId}-${new Date().toISOString().split('T')[0]}.csv`
    exportService.downloadFile(response.data, filename)
  }

  return (
    <div className="container-custom py-4 sm:py-6 lg:py-8 max-w-7xl">
      <div className="mb-6">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h2 className="text-2xl sm:text-3xl font-bold text-gray-900">Match Results</h2>
            <p className="text-sm sm:text-base text-gray-600 mt-1">
              View candidate matching results and detailed analysis
            </p>
          </div>
          {matches.length > 0 && (
            <div className="w-full sm:w-auto">
              <ExportDropdown 
                onExportPDF={handleExportPDF}
                onExportCSV={handleExportCSV}
                disabled={loading}
              />
            </div>
          )}
        </div>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-6">
          <p className="text-red-800">{error}</p>
        </div>
      )}

      {!jobId && !loading && matches.length === 0 && (
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-6">
          <p className="text-blue-800">
            No job selected. Please run a match from the Upload page to see results.
          </p>
        </div>
      )}

      <CandidateList matches={matches} loading={loading} />
    </div>
  )
}

export default Results
