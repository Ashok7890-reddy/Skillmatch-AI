import React, { useEffect, useState } from 'react'
import { useAnalytics } from '../hooks/useAnalytics'
import TopSkillsChart from '../components/TopSkillsChart'
import SkillTrendsChart from '../components/SkillTrendsChart'
import CandidateStatistics from '../components/CandidateStatistics'
import SkillWordCloud from '../components/SkillWordCloud'
import exportService from '../services/exportService'

function Dashboard() {
  const { 
    fetchTopSkills, 
    fetchSkillTrends, 
    fetchCandidateStats,
    loading 
  } = useAnalytics()

  const [topSkills, setTopSkills] = useState([])
  const [skillTrends, setSkillTrends] = useState({})
  const [candidateStats, setCandidateStats] = useState(null)
  const [dateRange, setDateRange] = useState('90')
  const [selectedSkill, setSelectedSkill] = useState(null)
  const [exporting, setExporting] = useState(false)
  const [exportError, setExportError] = useState(null)

  useEffect(() => {
    loadAnalyticsData()
  }, [dateRange])

  const loadAnalyticsData = async () => {
    try {
      const params = { date_range: dateRange }
      
      const [skills, trends, stats] = await Promise.all([
        fetchTopSkills({ ...params, limit: 10 }),
        fetchSkillTrends(params),
        fetchCandidateStats(params)
      ])

      setTopSkills(skills)
      setSkillTrends(trends)
      setCandidateStats(stats)
    } catch (error) {
      console.error('Failed to load analytics:', error)
    }
  }

  const handleDateRangeChange = (newRange) => {
    setDateRange(newRange)
  }

  const handleSkillClick = (skillName) => {
    setSelectedSkill(skillName)
    console.log('Skill clicked:', skillName)
    // Could implement filtering logic here
  }

  const handleExportAnalytics = async () => {
    setExporting(true)
    setExportError(null)

    try {
      const analyticsData = {
        top_skills: topSkills,
        skill_trends: skillTrends,
        candidate_stats: candidateStats,
        date_range: dateRange,
        generated_at: new Date().toISOString()
      }

      const response = await exportService.exportAnalyticsPDF(analyticsData)
      const filename = `analytics-report-${new Date().toISOString().split('T')[0]}.pdf`
      exportService.downloadFile(response.data, filename)
    } catch (error) {
      setExportError(error.message || 'Failed to export analytics report')
      console.error('Export error:', error)
    } finally {
      setExporting(false)
    }
  }

  return (
    <div className="container-custom py-4 sm:py-6 lg:py-8 max-w-7xl">
      <div className="mb-6 sm:mb-8">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h2 className="text-2xl sm:text-3xl font-bold text-gray-900">Analytics Dashboard</h2>
            <p className="text-sm sm:text-base text-gray-600 mt-1 sm:mt-2">View insights, trends, and statistics across all candidates.</p>
          </div>
          {(topSkills.length > 0 || candidateStats) && (
            <button
              onClick={handleExportAnalytics}
              disabled={exporting || loading}
              className={`inline-flex items-center justify-center px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium transition-colors w-full sm:w-auto ${
                exporting || loading
                  ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
                  : 'bg-primary-600 text-white hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500'
              }`}
            >
              {exporting ? (
                <>
                  <svg className="animate-spin -ml-1 mr-2 h-4 w-4" fill="none" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                  </svg>
                  Exporting...
                </>
              ) : (
                <>
                  <svg className="-ml-1 mr-2 h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                  </svg>
                  <span className="hidden sm:inline">Export Report (PDF)</span>
                  <span className="sm:hidden">Export PDF</span>
                </>
              )}
            </button>
          )}
        </div>
      </div>

      {exportError && (
        <div className="mb-6 bg-red-50 border border-red-200 rounded-lg p-4">
          <div className="flex items-start">
            <svg className="h-5 w-5 text-red-400 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
            </svg>
            <div className="ml-3 flex-1">
              <p className="text-sm text-red-800">{exportError}</p>
              <button
                onClick={() => setExportError(null)}
                className="mt-2 text-xs text-red-600 hover:text-red-800 underline"
              >
                Dismiss
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Candidate Statistics */}
      <div className="mb-6 sm:mb-8">
        <CandidateStatistics data={candidateStats} loading={loading} />
      </div>

      {/* Charts Grid - Responsive Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 sm:gap-8 mb-6 sm:mb-8">
        {/* Top Skills Chart */}
        <div className="lg:col-span-2">
          <TopSkillsChart data={topSkills} loading={loading} />
        </div>

        {/* Skill Trends Chart */}
        <div className="lg:col-span-2">
          <SkillTrendsChart 
            data={skillTrends} 
            loading={loading}
            dateRange={dateRange}
            onDateRangeChange={handleDateRangeChange}
          />
        </div>

        {/* Skill Word Cloud */}
        <div className="lg:col-span-2">
          <SkillWordCloud 
            data={topSkills} 
            loading={loading}
            onSkillClick={handleSkillClick}
          />
        </div>
      </div>

      {selectedSkill && (
        <div className="mt-4 p-4 bg-blue-50 border border-blue-200 rounded-lg">
          <p className="text-sm text-blue-800">
            Filtered by skill: <strong>{selectedSkill}</strong>
            <button 
              onClick={() => setSelectedSkill(null)}
              className="ml-2 text-blue-600 hover:text-blue-800 underline"
            >
              Clear filter
            </button>
          </p>
        </div>
      )}
    </div>
  )
}

export default Dashboard
