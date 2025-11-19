import api from './api'

/**
 * Matching engine service
 */
const matchService = {
  /**
   * Match a single resume to a job description
   * @param {string} resumeId - Resume document ID
   * @param {string} jobId - Job description ID
   * @returns {Promise} Match result with score and analysis
   */
  matchSingle: async (resumeId, jobId) => {
    return api.post('/match/single', { 
      resume_id: resumeId, 
      job_id: jobId,
      save_result: true
    })
  },

  /**
   * Match multiple resumes to a job description (batch)
   * @param {Array<string>} resumeIds - Array of resume IDs
   * @param {string} jobId - Job description ID
   * @returns {Promise} Array of match results
   */
  matchBatch: async (resumeIds, jobId) => {
    return api.post('/match/batch', { 
      resume_ids: resumeIds, 
      job_id: jobId,
      save_results: true,
      use_parallel: true
    })
  },

  /**
   * Get all match results for a specific job
   * @param {string} jobId - Job ID
   * @param {Object} params - Query parameters (sort, filter)
   * @returns {Promise} List of match results
   */
  getMatchResultsByJob: async (jobId, params = {}) => {
    return api.get(`/match/results/${jobId}`, { params })
  },

  /**
   * Get detailed match analysis
   * @param {string} matchId - Match result ID
   * @returns {Promise} Detailed match information
   */
  getMatchDetails: async (matchId) => {
    return api.get(`/match/details/${matchId}`)
  }
}

export default matchService
