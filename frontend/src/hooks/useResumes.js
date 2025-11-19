import { useCallback } from 'react'
import { useAppContext } from '../context/AppContext'
import { ActionTypes } from '../context/AppContext'
import { documentService } from '../services'

/**
 * Custom hook for resume management
 */
export function useResumes() {
  const { state, dispatch } = useAppContext()

  const uploadResume = useCallback(async (file) => {
    try {
      dispatch({ type: ActionTypes.SET_RESUMES_LOADING, payload: true })
      dispatch({ type: ActionTypes.CLEAR_ERROR })
      
      const result = await documentService.uploadDocument(file, 'resume')
      dispatch({ type: ActionTypes.ADD_RESUME, payload: result })
      
      return result
    } catch (error) {
      dispatch({ type: ActionTypes.SET_ERROR, payload: error })
      throw error
    } finally {
      dispatch({ type: ActionTypes.SET_RESUMES_LOADING, payload: false })
    }
  }, [dispatch])

  const deleteResume = useCallback(async (resumeId) => {
    try {
      dispatch({ type: ActionTypes.SET_RESUMES_LOADING, payload: true })
      dispatch({ type: ActionTypes.CLEAR_ERROR })
      
      await documentService.deleteDocument(resumeId)
      dispatch({ type: ActionTypes.DELETE_RESUME, payload: resumeId })
    } catch (error) {
      dispatch({ type: ActionTypes.SET_ERROR, payload: error })
      throw error
    } finally {
      dispatch({ type: ActionTypes.SET_RESUMES_LOADING, payload: false })
    }
  }, [dispatch])

  const fetchResumes = useCallback(async (params) => {
    try {
      dispatch({ type: ActionTypes.SET_RESUMES_LOADING, payload: true })
      dispatch({ type: ActionTypes.CLEAR_ERROR })
      
      const resumes = await documentService.listDocuments({ ...params, type: 'resume' })
      dispatch({ type: ActionTypes.SET_RESUMES, payload: resumes })
      
      return resumes
    } catch (error) {
      dispatch({ type: ActionTypes.SET_ERROR, payload: error })
      throw error
    } finally {
      dispatch({ type: ActionTypes.SET_RESUMES_LOADING, payload: false })
    }
  }, [dispatch])

  return {
    resumes: state.resumes,
    loading: state.loading.resumes,
    error: state.error,
    uploadResume,
    deleteResume,
    fetchResumes
  }
}
