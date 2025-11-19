import api from './api'

/**
 * Document upload and management service
 */
const documentService = {
  /**
   * Upload a document (resume or job description)
   * @param {File} file - The file to upload
   * @param {string} candidateName - Candidate name (optional)
   * @returns {Promise} Response with document ID and metadata
   */
  uploadDocument: async (file, candidateName = null) => {
    const formData = new FormData()
    formData.append('file', file)
    if (candidateName) {
      formData.append('candidate_name', candidateName)
    }
    formData.append('process', 'true')

    return api.post('/documents/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  },

  /**
   * Get document details by ID
   * @param {string} documentId - Document ID
   * @returns {Promise} Document metadata
   */
  getDocument: async (documentId) => {
    return api.get(`/documents/${documentId}`)
  },

  /**
   * Delete a document
   * @param {string} documentId - Document ID
   * @returns {Promise} Deletion confirmation
   */
  deleteDocument: async (documentId) => {
    return api.delete(`/documents/${documentId}`)
  },

  /**
   * List all documents
   * @param {Object} params - Query parameters (page, limit, type)
   * @returns {Promise} List of documents
   */
  listDocuments: async (params = {}) => {
    return api.get('/documents/', { params })
  }
}

export default documentService
