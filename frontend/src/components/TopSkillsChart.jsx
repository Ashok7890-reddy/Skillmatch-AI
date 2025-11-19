import React, { useEffect, useState } from 'react'
import { Bar } from 'react-chartjs-2'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js'

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
)

function TopSkillsChart({ data, loading }) {
  const [chartData, setChartData] = useState(null)

  useEffect(() => {
    if (data && data.length > 0) {
      const labels = data.map(skill => skill.skill_name || skill.name)
      const counts = data.map(skill => skill.count)
      const percentages = data.map(skill => skill.percentage || 0)

      setChartData({
        labels,
        datasets: [
          {
            label: 'Frequency',
            data: counts,
            backgroundColor: 'rgba(59, 130, 246, 0.8)',
            borderColor: 'rgba(59, 130, 246, 1)',
            borderWidth: 1,
            hoverBackgroundColor: 'rgba(59, 130, 246, 1)',
          }
        ]
      })
    }
  }, [data])

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        display: false
      },
      title: {
        display: true,
        text: 'Top Skills Across All Candidates',
        font: {
          size: window.innerWidth < 640 ? 14 : 16,
          weight: 'bold'
        }
      },
      tooltip: {
        callbacks: {
          label: function(context) {
            const skill = data[context.dataIndex]
            const count = context.parsed.y
            const percentage = skill.percentage || 0
            return [
              `Count: ${count}`,
              `Percentage: ${percentage.toFixed(1)}%`
            ]
          }
        }
      }
    },
    scales: {
      y: {
        beginAtZero: true,
        ticks: {
          precision: 0,
          font: {
            size: window.innerWidth < 640 ? 10 : 12
          }
        },
        title: {
          display: window.innerWidth >= 640,
          text: 'Number of Candidates',
          font: {
            size: 12
          }
        }
      },
      x: {
        ticks: {
          maxRotation: window.innerWidth < 640 ? 90 : 45,
          minRotation: window.innerWidth < 640 ? 90 : 45,
          font: {
            size: window.innerWidth < 640 ? 9 : 11
          }
        }
      }
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64 sm:h-80 lg:h-96 bg-white rounded-lg shadow p-4 sm:p-6">
        <div className="text-center">
          <div className="animate-spin rounded-full h-10 w-10 sm:h-12 sm:w-12 border-b-2 border-primary-500 mx-auto"></div>
          <p className="mt-4 text-sm sm:text-base text-gray-600">Loading top skills...</p>
        </div>
      </div>
    )
  }

  if (!data || data.length === 0) {
    return (
      <div className="flex items-center justify-center h-64 sm:h-80 lg:h-96 bg-white rounded-lg shadow p-4 sm:p-6">
        <p className="text-sm sm:text-base text-gray-500">No skill data available</p>
      </div>
    )
  }

  return (
    <div className="bg-white rounded-lg shadow p-4 sm:p-6">
      <div className="h-64 sm:h-80 lg:h-96">
        {chartData && <Bar data={chartData} options={options} />}
      </div>
    </div>
  )
}

export default TopSkillsChart
