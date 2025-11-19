import React, { useState } from 'react'

/**
 * SkillComparison component provides visual representation of skill overlap
 * Shows matched vs missing skills with interactive tooltips
 */
function SkillComparison({ matchedSkills = [], missingSkills = [], skillOverlapPercentage = 0 }) {
  const [hoveredSkill, setHoveredSkill] = useState(null)
  const [tooltipPosition, setTooltipPosition] = useState({ x: 0, y: 0 })

  const totalMatchedCount = matchedSkills.length
  const totalMissingCount = missingSkills.length
  const totalSkills = totalMatchedCount + totalMissingCount

  const handleMouseEnter = (skill, event) => {
    setHoveredSkill(skill)
    setTooltipPosition({
      x: event.clientX,
      y: event.clientY
    })
  }

  const handleMouseMove = (event) => {
    if (hoveredSkill) {
      setTooltipPosition({
        x: event.clientX,
        y: event.clientY
      })
    }
  }

  const handleMouseLeave = () => {
    setHoveredSkill(null)
  }

  const getCategoryColor = (category) => {
    switch (category) {
      case 'technical':
        return '#8b5cf6' // purple
      case 'soft_skill':
        return '#3b82f6' // blue
      case 'certification':
        return '#10b981' // green
      case 'tool':
        return '#f97316' // orange
      case 'language':
        return '#ec4899' // pink
      default:
        return '#6b7280' // gray
    }
  }

  return (
    <div className="space-y-6">
      {/* Bar Chart Visualization */}
      <div className="bg-white rounded-lg shadow-md p-6">
        <h3 className="text-xl font-bold text-gray-900 mb-4">Skill Overview</h3>
        
        <div className="space-y-4">
          {/* Matched Skills Bar */}
          <div>
            <div className="flex justify-between items-center mb-2">
              <span className="text-sm font-medium text-gray-700">Matched Skills</span>
              <span className="text-sm font-semibold text-green-600">{totalMatchedCount}</span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-8 overflow-hidden">
              <div
                className="bg-green-500 h-full flex items-center justify-center text-white text-sm font-medium transition-all duration-300"
                style={{ width: totalSkills > 0 ? `${(totalMatchedCount / totalSkills) * 100}%` : '0%' }}
              >
                {totalSkills > 0 && totalMatchedCount > 0 && (
                  <span>{((totalMatchedCount / totalSkills) * 100).toFixed(0)}%</span>
                )}
              </div>
            </div>
          </div>

          {/* Missing Skills Bar */}
          <div>
            <div className="flex justify-between items-center mb-2">
              <span className="text-sm font-medium text-gray-700">Missing Skills</span>
              <span className="text-sm font-semibold text-orange-600">{totalMissingCount}</span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-8 overflow-hidden">
              <div
                className="bg-orange-500 h-full flex items-center justify-center text-white text-sm font-medium transition-all duration-300"
                style={{ width: totalSkills > 0 ? `${(totalMissingCount / totalSkills) * 100}%` : '0%' }}
              >
                {totalSkills > 0 && totalMissingCount > 0 && (
                  <span>{((totalMissingCount / totalSkills) * 100).toFixed(0)}%</span>
                )}
              </div>
            </div>
          </div>
        </div>

        {/* Summary Stats */}
        <div className="mt-6 pt-6 border-t border-gray-200 grid grid-cols-3 gap-4">
          <div className="text-center">
            <div className="text-2xl font-bold text-gray-900">{totalSkills}</div>
            <div className="text-xs text-gray-600">Total Skills</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-green-600">{totalMatchedCount}</div>
            <div className="text-xs text-gray-600">Matched</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-orange-600">{totalMissingCount}</div>
            <div className="text-xs text-gray-600">Missing</div>
          </div>
        </div>
      </div>

      {/* Circular Overlap Visualization */}
      <div className="bg-white rounded-lg shadow-md p-6">
        <h3 className="text-xl font-bold text-gray-900 mb-4">Skill Overlap</h3>
        
        <div className="flex items-center justify-center py-8">
          <div className="relative w-64 h-64">
            {/* Background Circle */}
            <svg className="w-full h-full transform -rotate-90">
              {/* Background track */}
              <circle
                cx="128"
                cy="128"
                r="100"
                fill="none"
                stroke="#e5e7eb"
                strokeWidth="24"
              />
              {/* Progress circle */}
              <circle
                cx="128"
                cy="128"
                r="100"
                fill="none"
                stroke="#10b981"
                strokeWidth="24"
                strokeDasharray={`${2 * Math.PI * 100}`}
                strokeDashoffset={`${2 * Math.PI * 100 * (1 - skillOverlapPercentage / 100)}`}
                strokeLinecap="round"
                className="transition-all duration-500"
              />
            </svg>
            
            {/* Center Text */}
            <div className="absolute inset-0 flex flex-col items-center justify-center">
              <div className="text-4xl font-bold text-gray-900">
                {skillOverlapPercentage.toFixed(0)}%
              </div>
              <div className="text-sm text-gray-600 mt-1">Overlap</div>
            </div>
          </div>
        </div>

        <div className="text-center text-sm text-gray-600">
          {skillOverlapPercentage >= 80 && "Excellent skill match!"}
          {skillOverlapPercentage >= 60 && skillOverlapPercentage < 80 && "Good skill alignment"}
          {skillOverlapPercentage >= 40 && skillOverlapPercentage < 60 && "Moderate skill match"}
          {skillOverlapPercentage < 40 && "Significant skill gaps present"}
        </div>
      </div>

      {/* Interactive Skill Bubbles */}
      <div className="bg-white rounded-lg shadow-md p-6">
        <h3 className="text-xl font-bold text-gray-900 mb-4">Skill Distribution</h3>
        
        <div className="space-y-6">
          {/* Matched Skills Bubbles */}
          {totalMatchedCount > 0 && (
            <div>
              <h4 className="text-sm font-semibold text-gray-700 mb-3 flex items-center">
                <span className="w-3 h-3 bg-green-500 rounded-full mr-2"></span>
                Matched Skills
              </h4>
              <div 
                className="flex flex-wrap gap-2"
                onMouseMove={handleMouseMove}
              >
                {matchedSkills.map((skill, index) => (
                  <div
                    key={`matched-${skill.id || index}`}
                    className="relative inline-flex items-center justify-center px-4 py-2 rounded-full text-sm font-medium text-white cursor-pointer transition-transform hover:scale-110"
                    style={{ 
                      backgroundColor: getCategoryColor(skill.category),
                      minWidth: '60px'
                    }}
                    onMouseEnter={(e) => handleMouseEnter(skill, e)}
                    onMouseLeave={handleMouseLeave}
                  >
                    {skill.name}
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Missing Skills Bubbles */}
          {totalMissingCount > 0 && (
            <div>
              <h4 className="text-sm font-semibold text-gray-700 mb-3 flex items-center">
                <span className="w-3 h-3 bg-orange-500 rounded-full mr-2"></span>
                Missing Skills
              </h4>
              <div 
                className="flex flex-wrap gap-2"
                onMouseMove={handleMouseMove}
              >
                {missingSkills.map((skill, index) => (
                  <div
                    key={`missing-${skill.id || index}`}
                    className="relative inline-flex items-center justify-center px-4 py-2 rounded-full text-sm font-medium bg-gray-200 text-gray-700 border-2 border-dashed border-gray-400 cursor-pointer transition-transform hover:scale-110"
                    style={{ minWidth: '60px' }}
                    onMouseEnter={(e) => handleMouseEnter(skill, e)}
                    onMouseLeave={handleMouseLeave}
                  >
                    {skill.name}
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Tooltip */}
      {hoveredSkill && (
        <div
          className="fixed z-50 bg-gray-900 text-white px-4 py-3 rounded-lg shadow-lg text-sm pointer-events-none"
          style={{
            left: `${tooltipPosition.x + 10}px`,
            top: `${tooltipPosition.y + 10}px`,
            maxWidth: '250px'
          }}
        >
          <div className="font-semibold mb-1">{hoveredSkill.name}</div>
          <div className="text-xs text-gray-300">
            Category: {hoveredSkill.category?.replace('_', ' ') || 'N/A'}
          </div>
          {hoveredSkill.relevance_score && (
            <div className="text-xs text-gray-300 mt-1">
              Relevance: {(hoveredSkill.relevance_score * 100).toFixed(0)}%
            </div>
          )}
          {hoveredSkill.normalized_name && hoveredSkill.normalized_name !== hoveredSkill.name && (
            <div className="text-xs text-gray-400 mt-1">
              Also known as: {hoveredSkill.normalized_name}
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default SkillComparison
