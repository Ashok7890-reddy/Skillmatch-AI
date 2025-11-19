import { useCallback } from 'react'
import { useAppContext } from '../context/AppContext'
import { ActionTypes } from '../context/AppContext'
import { matchService } from '../services'

/**
 * Custom hook for match operations
 */
export function useMatches() {
  const { state, dispatch } = useAppContext()

  const matchSingle = useCallback(async (resumeId, jobId) => {
    try {
      dispatch({ type: ActionTypes.SET_MATCHES_LOADING, payload: true })
      dispatch({ type: ActionTypes.CLEAR_ERROR })
      
      const result = await matchService.matchSingle(resumeId, jobId)
      dispatch({ type: ActionTypes.ADD_MATCH, payload: result })
      
      return result
    } catch (error) {
      dispatch({ type: ActionTypes.SET_ERROR, payload: error })
      throw error
    } finally {
      dispatch({ type: ActionTypes.SET_MATCHES_LOADING, payload: false })
    }
  }, [dispatch])

  const matchBatch = useCallback(async (resumeIds, jobId) => {
    try {
      dispatch({ type: ActionTypes.SET_MATCHES_LOADING, payload: true })
      dispatch({ type: ActionTypes.CLEAR_ERROR })
      
      const results = await matchService.matchBatch(resumeIds, jobId)
      dispatch({ type: ActionTypes.SET_MATCHES, payload: results })
      
      return results
    } catch (error) {
      dispatch({ type: ActionTypes.SET_ERROR, payload: error })
      throw error
    } finally {
      dispatch({ type: ActionTypes.SET_MATCHES_LOADING, payload: false })
    }
  }, [dispatch])

  const fetchMatchesByJob = useCallback(async (jobId, params) => {
    try {
      dispatch({ type: ActionTypes.SET_MATCHES_LOADING, payload: true })
      dispatch({ type: ActionTypes.CLEAR_ERROR })
      
      const matches = await matchService.getMatchResultsByJob(jobId, params)
      dispatch({ type: ActionTypes.SET_MATCHES, payload: matches })
      
      return matches
    } catch (error) {
      dispatch({ type: ActionTypes.SET_ERROR, payload: error })
      throw error
    } finally {
      dispatch({ type: ActionTypes.SET_MATCHES_LOADING, payload: false })
    }
  }, [dispatch])

  const getMatchDetails = useCallback(async (matchId) => {
    try {
      dispatch({ type: ActionTypes.SET_MATCHES_LOADING, payload: true })
      dispatch({ type: ActionTypes.CLEAR_ERROR })
      
      const details = await matchService.getMatchDetails(matchId)
      return details
    } catch (error) {
      dispatch({ type: ActionTypes.SET_ERROR, payload: error })
      throw error
    } finally {
      dispatch({ type: ActionTypes.SET_MATCHES_LOADING, payload: false })
    }
  }, [dispatch])

  return {
    matches: state.matches,
    loading: state.loading.matches,
    error: state.error,
    matchSingle,
    matchBatch,
    fetchMatchesByJob,
    getMatchDetails
  }
}
