import React, { useEffect, useState } from 'react'
import { Line } from 'react-chartjs-2'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js'

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
)

function SkillTrendsChart({ data, loading, dateRange, onDateRangeChange }) {
  const [chartData, setChartData] = useState(null)

  useEffect(() => {
    if (data && Object.keys(data).length > 0) {
      // Extract unique dates from all skills
      const allDates = new Set()
      Object.values(data).forEach(skillData => {
        skillData.forEach(point => allDates.add(point.date))
      })
      const sortedDates = Array.from(allDates).sort()

      // Generate colors for each skill
      const colors = [
        'rgba(59, 130, 246, 1)',   // blue
        'rgba(16, 185, 129, 1)',   // green
        'rgba(245, 158, 11, 1)',   // amber
        'rgba(239, 68, 68, 1)',    // red
        'rgba(139, 92, 246, 1)',   // purple
        'rgba(236, 72, 153, 1)',   // pink
      ]

      const datasets = Object.keys(data).map((skillName, index) => {
        const skillData = data[skillName]
        const dataPoints = sortedDates.map(date => {
          const point = skillData.find(p => p.date === date)
          return point ? point.count : 0
        })

        const color = colors[index % colors.length]

        return {
          label: skillName,
          data: dataPoints,
          borderColor: color,
          backgroundColor: color.replace('1)', '0.1)'),
          tension: 0.3,
          pointRadius: 4,
          pointHoverRadius: 6
        }
      })

      setChartData({
        labels: sortedDates,
        datasets
      })
    }
  }, [data])

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        display: true,
        position: 'top',
      },
      title: {
        display: true,
        text: 'Skill Demand Trends Over Time',
        font: {
          size: 16,
          weight: 'bold'
        }
      },
      tooltip: {
        mode: 'index',
        intersect: false,
      }
    },
    scales: {
      y: {
        beginAtZero: true,
        ticks: {
          precision: 0
        },
        title: {
          display: true,
          text: 'Demand Count'
        }
      },
      x: {
        title: {
          display: true,
          text: 'Date'
        }
      }
    },
    interaction: {
      mode: 'nearest',
      axis: 'x',
      intersect: false
    }
  }

  const handleDateRangeChange = (e) => {
    if (onDateRangeChange) {
      onDateRangeChange(e.target.value)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96 bg-white rounded-lg shadow p-6">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading skill trends...</p>
        </div>
      </div>
    )
  }

  if (!data || Object.keys(data).length === 0) {
    return (
      <div className="flex items-center justify-center h-96 bg-white rounded-lg shadow p-6">
        <p className="text-gray-500">No trend data available</p>
      </div>
    )
  }

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <div className="mb-4 flex justify-end">
        <div className="flex items-center gap-2">
          <label htmlFor="dateRange" className="text-sm font-medium text-gray-700">
            Date Range:
          </label>
          <select
            id="dateRange"
            value={dateRange || '90'}
            onChange={handleDateRangeChange}
            className="px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="30">Last 30 days</option>
            <option value="60">Last 60 days</option>
            <option value="90">Last 90 days</option>
            <option value="180">Last 6 months</option>
            <option value="365">Last year</option>
          </select>
        </div>
      </div>
      <div className="h-96">
        {chartData && <Line data={chartData} options={options} />}
      </div>
    </div>
  )
}

export default SkillTrendsChart
