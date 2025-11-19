import api from './api'

/**
 * Analytics and insights service
 */
const analyticsService = {
  /**
   * Get top skills across all candidates
   * @param {Object} params - Query parameters (limit, dateRange)
   * @returns {Promise} Top skills with frequency data
   */
  getTopSkills: async (params = {}) => {
    return api.get('/analytics/skills/top', { params })
  },

  /**
   * Get skill trends over time
   * @param {Object} params - Query parameters (dateRange, skills)
   * @returns {Promise} Trend data for skills
   */
  getSkillTrends: async (params = {}) => {
    return api.get('/analytics/skills/trends', { params })
  },

  /**
   * Get candidate pool statistics
   * @param {Object} params - Query parameters (jobId, dateRange)
   * @returns {Promise} Statistics about candidates
   */
  getCandidateStats: async (params = {}) => {
    return api.get('/analytics/candidates/stats', { params })
  },

  /**
   * Get match score distribution
   * @param {Object} params - Query parameters (jobId, dateRange)
   * @returns {Promise} Distribution of match scores
   */
  getMatchDistribution: async (params = {}) => {
    return api.get('/analytics/matches/distribution', { params })
  }
}

export default analyticsService
