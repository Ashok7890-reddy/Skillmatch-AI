import api from './api'

/**
 * Export and reporting service
 */
const exportService = {
  /**
   * Export match results as PDF
   * @param {Object} data - Export data (jobId, matchIds)
   * @returns {Promise} PDF file blob
   */
  exportMatchesPDF: async (data) => {
    return api.post('/export/matches/pdf', data, {
      responseType: 'blob'
    })
  },

  /**
   * Export match results as CSV
   * @param {Object} data - Export data (jobId, matchIds)
   * @returns {Promise} CSV file blob
   */
  exportMatchesCSV: async (data) => {
    return api.post('/export/matches/csv', data, {
      responseType: 'blob'
    })
  },

  /**
   * Export analytics report as PDF
   * @param {Object} data - Analytics data to export
   * @returns {Promise} PDF file blob
   */
  exportAnalyticsPDF: async (data) => {
    return api.post('/export/analytics/pdf', data, {
      responseType: 'blob'
    })
  },

  /**
   * Helper function to trigger file download
   * @param {Blob} blob - File blob
   * @param {string} filename - Desired filename
   */
  downloadFile: (blob, filename) => {
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = filename
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
  }
}

export default exportService
