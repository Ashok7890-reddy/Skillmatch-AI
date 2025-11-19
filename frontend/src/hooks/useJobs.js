import { useCallback } from 'react'
import { useAppContext } from '../context/AppContext'
import { ActionTypes } from '../context/AppContext'
import { jobService } from '../services'

/**
 * Custom hook for job management
 */
export function useJobs() {
  const { state, dispatch } = useAppContext()

  const createJob = useCallback(async (jobData) => {
    try {
      dispatch({ type: ActionTypes.SET_JOBS_LOADING, payload: true })
      dispatch({ type: ActionTypes.CLEAR_ERROR })
      
      const result = await jobService.createJob(jobData)
      dispatch({ type: ActionTypes.ADD_JOB, payload: result })
      
      return result
    } catch (error) {
      dispatch({ type: ActionTypes.SET_ERROR, payload: error })
      throw error
    } finally {
      dispatch({ type: ActionTypes.SET_JOBS_LOADING, payload: false })
    }
  }, [dispatch])

  const updateJob = useCallback(async (jobId, jobData) => {
    try {
      dispatch({ type: ActionTypes.SET_JOBS_LOADING, payload: true })
      dispatch({ type: ActionTypes.CLEAR_ERROR })
      
      const result = await jobService.updateJob(jobId, jobData)
      dispatch({ type: ActionTypes.UPDATE_JOB, payload: result })
      
      return result
    } catch (error) {
      dispatch({ type: ActionTypes.SET_ERROR, payload: error })
      throw error
    } finally {
      dispatch({ type: ActionTypes.SET_JOBS_LOADING, payload: false })
    }
  }, [dispatch])

  const deleteJob = useCallback(async (jobId) => {
    try {
      dispatch({ type: ActionTypes.SET_JOBS_LOADING, payload: true })
      dispatch({ type: ActionTypes.CLEAR_ERROR })
      
      await jobService.deleteJob(jobId)
      dispatch({ type: ActionTypes.DELETE_JOB, payload: jobId })
    } catch (error) {
      dispatch({ type: ActionTypes.SET_ERROR, payload: error })
      throw error
    } finally {
      dispatch({ type: ActionTypes.SET_JOBS_LOADING, payload: false })
    }
  }, [dispatch])

  const fetchJobs = useCallback(async (params) => {
    try {
      dispatch({ type: ActionTypes.SET_JOBS_LOADING, payload: true })
      dispatch({ type: ActionTypes.CLEAR_ERROR })
      
      const jobs = await jobService.listJobs(params)
      dispatch({ type: ActionTypes.SET_JOBS, payload: jobs })
      
      return jobs
    } catch (error) {
      dispatch({ type: ActionTypes.SET_ERROR, payload: error })
      throw error
    } finally {
      dispatch({ type: ActionTypes.SET_JOBS_LOADING, payload: false })
    }
  }, [dispatch])

  const getJob = useCallback(async (jobId) => {
    try {
      dispatch({ type: ActionTypes.SET_JOBS_LOADING, payload: true })
      dispatch({ type: ActionTypes.CLEAR_ERROR })
      
      const job = await jobService.getJob(jobId)
      return job
    } catch (error) {
      dispatch({ type: ActionTypes.SET_ERROR, payload: error })
      throw error
    } finally {
      dispatch({ type: ActionTypes.SET_JOBS_LOADING, payload: false })
    }
  }, [dispatch])

  return {
    jobs: state.jobs,
    loading: state.loading.jobs,
    error: state.error,
    createJob,
    updateJob,
    deleteJob,
    fetchJobs,
    getJob
  }
}
