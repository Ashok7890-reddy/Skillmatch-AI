import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'

/**
 * CandidateList component displays ranked list of candidates with match scores
 * Supports sorting and provides visual indicators for qualification levels
 */
function CandidateList({ matches = [], loading = false }) {
  const navigate = useNavigate()
  const [sortBy, setSortBy] = useState('score')
  const [sortOrder, setSortOrder] = useState('desc')

  const getQualificationColor = (level) => {
    switch (level) {
      case 'Strong Match':
        return 'bg-green-100 text-green-800 border-green-300'
      case 'Good Match':
        return 'bg-blue-100 text-blue-800 border-blue-300'
      case 'Moderate Match':
        return 'bg-yellow-100 text-yellow-800 border-yellow-300'
      case 'Weak Match':
        return 'bg-red-100 text-red-800 border-red-300'
      default:
        return 'bg-gray-100 text-gray-800 border-gray-300'
    }
  }

  const getScoreColor = (score) => {
    if (score >= 80) return 'text-green-600'
    if (score >= 60) return 'text-blue-600'
    if (score >= 40) return 'text-yellow-600'
    return 'text-red-600'
  }

  const sortedMatches = [...matches].sort((a, b) => {
    let comparison = 0

    switch (sortBy) {
      case 'score':
        comparison = (b.match_score || 0) - (a.match_score || 0)
        break
      case 'name':
        const nameA = (a.candidate_name || '').toLowerCase()
        const nameB = (b.candidate_name || '').toLowerCase()
        comparison = nameA.localeCompare(nameB)
        break
      case 'date':
        const dateA = new Date(a.created_at || 0)
        const dateB = new Date(b.created_at || 0)
        comparison = dateB - dateA
        break
      default:
        comparison = 0
    }

    return sortOrder === 'asc' ? -comparison : comparison
  })

  const handleSort = (newSortBy) => {
    if (sortBy === newSortBy) {
      setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc')
    } else {
      setSortBy(newSortBy)
      setSortOrder('desc')
    }
  }

  const handleCandidateClick = (matchId) => {
    navigate(`/results/${matchId}`)
  }

  const handleKeyPress = (event, matchId) => {
    if (event.key === 'Enter' || event.key === ' ') {
      event.preventDefault()
      handleCandidateClick(matchId)
    }
  }

  const formatDate = (dateString) => {
    if (!dateString) return 'N/A'
    const date = new Date(dateString)
    return date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric'
    })
  }

  if (loading) {
    return (
      <div className="flex justify-center items-center py-12">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  if (matches.length === 0) {
    return (
      <div className="text-center py-12">
        <svg className="mx-auto h-12 w-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20 13V6a2 2 0 00-2-2H6a2 2 0 00-2 2v7m16 0v5a2 2 0 01-2 2H6a2 2 0 01-2-2v-5m16 0h-2.586a1 1 0 00-.707.293l-2.414 2.414a1 1 0 01-.707.293h-3.172a1 1 0 01-.707-.293l-2.414-2.414A1 1 0 006.586 13H4" />
        </svg>
        <h3 className="mt-2 text-sm font-medium text-gray-900">No candidates found</h3>
        <p className="mt-1 text-sm text-gray-500">Upload resumes and run matching to see results.</p>
      </div>
    )
  }

  return (
    <div className="space-y-4">
      <div className="bg-white rounded-lg shadow-sm p-3 sm:p-4">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-xs sm:text-sm font-medium text-gray-700">Sort by:</span>
            <button
              onClick={() => handleSort('score')}
              className={`px-2.5 sm:px-3 py-1 rounded-md text-xs sm:text-sm font-medium transition-colors ${
                sortBy === 'score'
                  ? 'bg-primary-600 text-white'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200 active:bg-gray-300'
              }`}
            >
              Score {sortBy === 'score' && (sortOrder === 'asc' ? '↑' : '↓')}
            </button>
            <button
              onClick={() => handleSort('name')}
              className={`px-2.5 sm:px-3 py-1 rounded-md text-xs sm:text-sm font-medium transition-colors ${
                sortBy === 'name'
                  ? 'bg-primary-600 text-white'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200 active:bg-gray-300'
              }`}
            >
              Name {sortBy === 'name' && (sortOrder === 'asc' ? '↑' : '↓')}
            </button>
            <button
              onClick={() => handleSort('date')}
              className={`px-2.5 sm:px-3 py-1 rounded-md text-xs sm:text-sm font-medium transition-colors ${
                sortBy === 'date'
                  ? 'bg-primary-600 text-white'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200 active:bg-gray-300'
              }`}
            >
              Date {sortBy === 'date' && (sortOrder === 'asc' ? '↑' : '↓')}
            </button>
          </div>
          <div className="text-xs sm:text-sm text-gray-600">
            {matches.length} {matches.length === 1 ? 'candidate' : 'candidates'}
          </div>
        </div>
      </div>

      <div className="space-y-3">
        {sortedMatches.map((match, index) => (
          <div
            key={match.id || index}
            onClick={() => handleCandidateClick(match.id)}
            onKeyPress={(e) => handleKeyPress(e, match.id)}
            tabIndex={0}
            role="button"
            aria-label={`View details for ${match.candidate_name || 'Unknown Candidate'} with ${match.match_score?.toFixed(1)}% match score`}
            className="bg-white rounded-lg shadow-sm hover:shadow-md transition-shadow cursor-pointer border border-gray-200 hover:border-primary-300 active:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2"
          >
            <div className="p-4 sm:p-5">
              {/* Mobile Layout */}
              <div className="sm:hidden space-y-3">
                <div className="flex items-start justify-between">
                  <div className="flex items-center space-x-3 flex-1 min-w-0">
                    <div className="flex-shrink-0">
                      <div className="w-10 h-10 bg-gradient-to-br from-primary-500 to-primary-600 rounded-full flex items-center justify-center text-white font-bold text-base">
                        {(match.candidate_name || 'C').charAt(0).toUpperCase()}
                      </div>
                    </div>
                    <div className="flex-1 min-w-0">
                      <h3 className="text-base font-semibold text-gray-900 truncate">
                        {match.candidate_name || 'Unknown Candidate'}
                      </h3>
                      <p className="text-xs text-gray-500">
                        {formatDate(match.created_at)}
                      </p>
                    </div>
                  </div>
                  <div className={`text-2xl font-bold ml-2 ${getScoreColor(match.match_score)}`}>
                    {match.match_score?.toFixed(1) || '0.0'}%
                  </div>
                </div>
                <div className="flex items-center justify-between">
                  <span
                    className={`inline-block px-2.5 py-1 rounded-full text-xs font-semibold border ${getQualificationColor(
                      match.qualification_level
                    )}`}
                  >
                    {match.qualification_level || 'N/A'}
                  </span>
                  {match.skill_overlap_percentage !== undefined && (
                    <div className="text-xs text-gray-500">
                      {match.skill_overlap_percentage.toFixed(0)}% skill overlap
                    </div>
                  )}
                </div>
              </div>

              {/* Desktop Layout */}
              <div className="hidden sm:flex items-center justify-between">
                <div className="flex-1">
                  <div className="flex items-center space-x-3">
                    <div className="flex-shrink-0">
                      <div className="w-12 h-12 bg-gradient-to-br from-primary-500 to-primary-600 rounded-full flex items-center justify-center text-white font-bold text-lg">
                        {(match.candidate_name || 'C').charAt(0).toUpperCase()}
                      </div>
                    </div>
                    <div className="flex-1 min-w-0">
                      <h3 className="text-lg font-semibold text-gray-900 truncate">
                        {match.candidate_name || 'Unknown Candidate'}
                      </h3>
                      <p className="text-sm text-gray-500">
                        Matched on {formatDate(match.created_at)}
                      </p>
                    </div>
                  </div>
                </div>

                <div className="flex items-center space-x-4 ml-4">
                  <div className="text-right">
                    <div className={`text-3xl font-bold ${getScoreColor(match.match_score)}`}>
                      {match.match_score?.toFixed(1) || '0.0'}%
                    </div>
                    {match.skill_overlap_percentage !== undefined && (
                      <div className="text-xs text-gray-500 mt-1">
                        {match.skill_overlap_percentage.toFixed(0)}% skill overlap
                      </div>
                    )}
                  </div>
                  <div>
                    <span
                      className={`inline-block px-3 py-1.5 rounded-full text-xs font-semibold border ${getQualificationColor(
                        match.qualification_level
                      )}`}
                    >
                      {match.qualification_level || 'N/A'}
                    </span>
                  </div>
                  <div className="text-gray-400">
                    <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                    </svg>
                  </div>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

export default CandidateList
