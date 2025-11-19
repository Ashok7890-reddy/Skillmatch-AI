import React, { useEffect, useRef, useState } from 'react'
import * as d3 from 'd3'

function SkillWordCloud({ data, loading, onSkillClick }) {
  const svgRef = useRef(null)
  const containerRef = useRef(null)
  const [dimensions, setDimensions] = useState({ width: 800, height: 500 })

  useEffect(() => {
    const updateDimensions = () => {
      if (containerRef.current) {
        const width = containerRef.current.offsetWidth
        const height = Math.max(500, width * 0.6)
        setDimensions({ width, height })
      }
    }

    updateDimensions()
    window.addEventListener('resize', updateDimensions)
    return () => window.removeEventListener('resize', updateDimensions)
  }, [])

  useEffect(() => {
    if (!data || data.length === 0 || !svgRef.current) return

    // Clear previous content
    d3.select(svgRef.current).selectAll('*').remove()

    const { width, height } = dimensions
    const svg = d3.select(svgRef.current)
      .attr('width', width)
      .attr('height', height)

    // Category colors
    const categoryColors = {
      'technical': '#3b82f6',      // blue
      'soft_skill': '#10b981',     // green
      'certification': '#f59e0b',  // amber
      'language': '#8b5cf6',       // purple
      'tool': '#ec4899',           // pink
      'default': '#6b7280'         // gray
    }

    // Find min and max counts for scaling
    const counts = data.map(d => d.count)
    const minCount = Math.min(...counts)
    const maxCount = Math.max(...counts)

    // Font size scale
    const fontScale = d3.scaleLinear()
      .domain([minCount, maxCount])
      .range([14, 60])

    // Create word positions using a simple spiral layout
    const words = data.map((skill, i) => {
      const fontSize = fontScale(skill.count)
      const angle = (i / data.length) * 2 * Math.PI
      const radius = (i / data.length) * Math.min(width, height) * 0.35
      
      return {
        text: skill.skill_name || skill.name,
        count: skill.count,
        category: skill.category || 'default',
        fontSize,
        x: width / 2 + radius * Math.cos(angle),
        y: height / 2 + radius * Math.sin(angle)
      }
    })

    // Create word elements
    const wordElements = svg.selectAll('text')
      .data(words)
      .enter()
      .append('text')
      .attr('class', 'word-cloud-text')
      .style('font-size', d => `${d.fontSize}px`)
      .style('font-weight', 'bold')
      .style('fill', d => categoryColors[d.category] || categoryColors.default)
      .style('cursor', 'pointer')
      .style('user-select', 'none')
      .attr('text-anchor', 'middle')
      .attr('x', d => d.x)
      .attr('y', d => d.y)
      .text(d => d.text)
      .style('opacity', 0)

    // Animate words appearing
    wordElements
      .transition()
      .duration(800)
      .delay((d, i) => i * 50)
      .style('opacity', 0.8)

    // Add hover effects
    wordElements
      .on('mouseover', function(event, d) {
        d3.select(this)
          .transition()
          .duration(200)
          .style('opacity', 1)
          .style('font-size', `${d.fontSize * 1.2}px`)
        
        // Show tooltip
        const tooltip = d3.select('body')
          .append('div')
          .attr('class', 'word-cloud-tooltip')
          .style('position', 'absolute')
          .style('background', 'rgba(0, 0, 0, 0.8)')
          .style('color', 'white')
          .style('padding', '8px 12px')
          .style('border-radius', '4px')
          .style('font-size', '14px')
          .style('pointer-events', 'none')
          .style('z-index', '1000')
          .html(`
            <strong>${d.text}</strong><br/>
            Count: ${d.count}<br/>
            Category: ${d.category}
          `)
          .style('left', `${event.pageX + 10}px`)
          .style('top', `${event.pageY - 10}px`)
      })
      .on('mouseout', function(event, d) {
        d3.select(this)
          .transition()
          .duration(200)
          .style('opacity', 0.8)
          .style('font-size', `${d.fontSize}px`)
        
        // Remove tooltip
        d3.selectAll('.word-cloud-tooltip').remove()
      })
      .on('click', function(event, d) {
        if (onSkillClick) {
          onSkillClick(d.text)
        }
      })

  }, [data, dimensions, onSkillClick])

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96 bg-white rounded-lg shadow p-6">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading word cloud...</p>
        </div>
      </div>
    )
  }

  if (!data || data.length === 0) {
    return (
      <div className="flex items-center justify-center h-96 bg-white rounded-lg shadow p-6">
        <p className="text-gray-500">No skill data available</p>
      </div>
    )
  }

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h3 className="text-lg font-bold mb-4">Skill Word Cloud</h3>
      <p className="text-sm text-gray-600 mb-4">
        Click on a skill to filter results. Size represents frequency.
      </p>
      
      {/* Legend */}
      <div className="flex flex-wrap gap-4 mb-4 text-sm">
        <div className="flex items-center gap-2">
          <div className="w-4 h-4 rounded" style={{ backgroundColor: '#3b82f6' }}></div>
          <span>Technical</span>
        </div>
        <div className="flex items-center gap-2">
          <div className="w-4 h-4 rounded" style={{ backgroundColor: '#10b981' }}></div>
          <span>Soft Skills</span>
        </div>
        <div className="flex items-center gap-2">
          <div className="w-4 h-4 rounded" style={{ backgroundColor: '#f59e0b' }}></div>
          <span>Certifications</span>
        </div>
        <div className="flex items-center gap-2">
          <div className="w-4 h-4 rounded" style={{ backgroundColor: '#8b5cf6' }}></div>
          <span>Languages</span>
        </div>
        <div className="flex items-center gap-2">
          <div className="w-4 h-4 rounded" style={{ backgroundColor: '#ec4899' }}></div>
          <span>Tools</span>
        </div>
      </div>

      <div ref={containerRef} className="w-full">
        <svg ref={svgRef} className="w-full"></svg>
      </div>
    </div>
  )
}

export default SkillWordCloud
