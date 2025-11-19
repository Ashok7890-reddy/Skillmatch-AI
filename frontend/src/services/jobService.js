import api from './api'

/**
 * Job management service
 */
const jobService = {
  /**
   * Create a new job description
   * @param {Object} jobData - Job data (title, company, description)
   * @returns {Promise} Created job with ID
   */
  createJob: async (jobData) => {
    return api.post('/jobs', { ...jobData, process: true })
  },

  /**
   * Get all jobs
   * @param {Object} params - Query parameters (page, limit, search)
   * @returns {Promise} List of jobs
   */
  listJobs: async (params = {}) => {
    return api.get('/jobs', { params })
  },

  /**
   * Get job details by ID
   * @param {string} jobId - Job ID
   * @returns {Promise} Job details
   */
  getJob: async (jobId) => {
    return api.get(`/jobs/${jobId}`)
  },

  /**
   * Update a job description
   * @param {string} jobId - Job ID
   * @param {Object} jobData - Updated job data
   * @returns {Promise} Updated job
   */
  updateJob: async (jobId, jobData) => {
    return api.put(`/jobs/${jobId}`, { ...jobData, reprocess: true })
  },

  /**
   * Delete a job
   * @param {string} jobId - Job ID
   * @returns {Promise} Deletion confirmation
   */
  deleteJob: async (jobId) => {
    return api.delete(`/jobs/${jobId}`)
  }
}

export default jobService
