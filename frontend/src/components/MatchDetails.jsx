import React, { useState, useEffect } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { useMatches } from '../hooks/useMatches'
import SkillComparison from './SkillComparison'

/**
 * MatchDetails component displays detailed match analysis for a candidate
 * Shows matched skills, missing skills, and skill categories
 */
function MatchDetails() {
  const { matchId } = useParams()
  const navigate = useNavigate()
  const { getMatchDetails, loading } = useMatches()
  
  const [matchDetails, setMatchDetails] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    const fetchDetails = async () => {
      try {
        setError(null)
        const details = await getMatchDetails(matchId)
        setMatchDetails(details)
      } catch (err) {
        setError(err.message || 'Failed to load match details')
      }
    }

    if (matchId) {
      fetchDetails()
    }
  }, [matchId, getMatchDetails])

  const handleBack = () => {
    navigate(-1)
  }

  const getQualificationColor = (level) => {
    switch (level) {
      case 'Strong Match':
        return 'text-green-700 bg-green-100'
      case 'Good Match':
        return 'text-blue-700 bg-blue-100'
      case 'Moderate Match':
        return 'text-yellow-700 bg-yellow-100'
      case 'Weak Match':
        return 'text-red-700 bg-red-100'
      default:
        return 'text-gray-700 bg-gray-100'
    }
  }

  const getCategoryColor = (category) => {
    switch (category) {
      case 'technical':
        return 'bg-purple-100 text-purple-800'
      case 'soft_skill':
        return 'bg-blue-100 text-blue-800'
      case 'certification':
        return 'bg-green-100 text-green-800'
      case 'tool':
        return 'bg-orange-100 text-orange-800'
      case 'language':
        return 'bg-pink-100 text-pink-800'
      default:
        return 'bg-gray-100 text-gray-800'
    }
  }

  const groupSkillsByCategory = (skills) => {
    const grouped = {}
    skills.forEach(skill => {
      const category = skill.category || 'other'
      if (!grouped[category]) {
        grouped[category] = []
      }
      grouped[category].push(skill)
    })
    return grouped
  }

  const formatCategoryName = (category) => {
    return category
      .split('_')
      .map(word => word.charAt(0).toUpperCase() + word.slice(1))
      .join(' ')
  }

  if (loading) {
    return (
      <div className="container mx-auto px-4 py-8">
        <div className="flex justify-center items-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="container mx-auto px-4 py-8">
        <div className="bg-red-50 border border-red-200 rounded-lg p-4">
          <p className="text-red-800">{error}</p>
          <button
            onClick={handleBack}
            className="mt-4 text-blue-600 hover:text-blue-800"
          >
            ← Go Back
          </button>
        </div>
      </div>
    )
  }

  if (!matchDetails) {
    return (
      <div className="container mx-auto px-4 py-8">
        <p className="text-gray-600">No match details found.</p>
        <button
          onClick={handleBack}
          className="mt-4 text-blue-600 hover:text-blue-800"
        >
          ← Go Back
        </button>
      </div>
    )
  }

  const groupedMatchedSkills = groupSkillsByCategory(matchDetails.matched_skills || [])
  const groupedMissingSkills = matchDetails.missing_skills 
    ? groupSkillsByCategory(matchDetails.missing_skills)
    : {}

  return (
    <div className="container mx-auto px-4 py-8">
      {/* Back Button */}
      <button
        onClick={handleBack}
        className="mb-6 flex items-center text-blue-600 hover:text-blue-800 transition-colors"
      >
        <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
        </svg>
        Back to Results
      </button>

      {/* Candidate Header */}
      <div className="bg-white rounded-lg shadow-md p-6 mb-6">
        <div className="flex justify-between items-start">
          <div>
            <h1 className="text-3xl font-bold text-gray-900 mb-2">
              {matchDetails.resume?.candidate_name || 'Candidate'}
            </h1>
            <p className="text-gray-600">
              {matchDetails.job?.title || 'Position'} at {matchDetails.job?.company || 'Company'}
            </p>
          </div>
          <div className="text-right">
            <div className="text-4xl font-bold text-blue-600 mb-2">
              {matchDetails.match_score?.toFixed(1)}%
            </div>
            <span className={`inline-block px-4 py-2 rounded-full text-sm font-semibold ${getQualificationColor(matchDetails.qualification_level)}`}>
              {matchDetails.qualification_level}
            </span>
          </div>
        </div>

        {/* Match Statistics */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-6 pt-6 border-t border-gray-200">
          <div className="text-center">
            <div className="text-2xl font-bold text-gray-900">
              {matchDetails.matched_skills?.length || 0}
            </div>
            <div className="text-sm text-gray-600">Matched Skills</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-gray-900">
              {matchDetails.missing_skills?.length || 0}
            </div>
            <div className="text-sm text-gray-600">Missing Skills</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-gray-900">
              {matchDetails.skill_overlap_percentage?.toFixed(0) || 0}%
            </div>
            <div className="text-sm text-gray-600">Skill Overlap</div>
          </div>
        </div>
      </div>

      {/* Matched Skills Section */}
      <div className="bg-white rounded-lg shadow-md p-6 mb-6">
        <h2 className="text-2xl font-bold text-gray-900 mb-4 flex items-center">
          <svg className="w-6 h-6 mr-2 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          Matched Skills
        </h2>

        {Object.keys(groupedMatchedSkills).length === 0 ? (
          <p className="text-gray-600">No matched skills found.</p>
        ) : (
          <div className="space-y-6">
            {Object.entries(groupedMatchedSkills).map(([category, skills]) => (
              <div key={category}>
                <h3 className="text-lg font-semibold text-gray-800 mb-3">
                  {formatCategoryName(category)}
                </h3>
                <div className="flex flex-wrap gap-2">
                  {skills.map((skill, index) => (
                    <span
                      key={`${skill.id}-${index}`}
                      className={`inline-flex items-center px-3 py-1.5 rounded-full text-sm font-medium ${getCategoryColor(category)}`}
                    >
                      {skill.name}
                      {skill.relevance_score && (
                        <span className="ml-2 text-xs opacity-75">
                          {(skill.relevance_score * 100).toFixed(0)}%
                        </span>
                      )}
                    </span>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Skill Comparison Visualization */}
      <SkillComparison
        matchedSkills={matchDetails.matched_skills || []}
        missingSkills={matchDetails.missing_skills || []}
        skillOverlapPercentage={matchDetails.skill_overlap_percentage || 0}
      />

      {/* Missing Skills Section */}
      {matchDetails.missing_skills && matchDetails.missing_skills.length > 0 && (
        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-2xl font-bold text-gray-900 mb-4 flex items-center">
            <svg className="w-6 h-6 mr-2 text-orange-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
            </svg>
            Missing Skills
          </h2>

          <div className="space-y-6">
            {Object.entries(groupedMissingSkills).map(([category, skills]) => (
              <div key={category}>
                <h3 className="text-lg font-semibold text-gray-800 mb-3">
                  {formatCategoryName(category)}
                </h3>
                <div className="flex flex-wrap gap-2">
                  {skills.map((skill, index) => (
                    <span
                      key={`${skill.id}-${index}`}
                      className="inline-flex items-center px-3 py-1.5 rounded-full text-sm font-medium bg-gray-100 text-gray-700 border border-gray-300"
                    >
                      {skill.name}
                    </span>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

export default MatchDetails
