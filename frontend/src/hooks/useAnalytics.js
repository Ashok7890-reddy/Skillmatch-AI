import { useCallback } from 'react'
import { useAppContext } from '../context/AppContext'
import { ActionTypes } from '../context/AppContext'
import { analyticsService } from '../services'

/**
 * Custom hook for analytics operations
 */
export function useAnalytics() {
  const { state, dispatch } = useAppContext()

  const fetchTopSkills = useCallback(async (params) => {
    try {
      dispatch({ type: ActionTypes.SET_ANALYTICS_LOADING, payload: true })
      dispatch({ type: ActionTypes.CLEAR_ERROR })
      
      const data = await analyticsService.getTopSkills(params)
      return data
    } catch (error) {
      dispatch({ type: ActionTypes.SET_ERROR, payload: error })
      throw error
    } finally {
      dispatch({ type: ActionTypes.SET_ANALYTICS_LOADING, payload: false })
    }
  }, [dispatch])

  const fetchSkillTrends = useCallback(async (params) => {
    try {
      dispatch({ type: ActionTypes.SET_ANALYTICS_LOADING, payload: true })
      dispatch({ type: ActionTypes.CLEAR_ERROR })
      
      const data = await analyticsService.getSkillTrends(params)
      return data
    } catch (error) {
      dispatch({ type: ActionTypes.SET_ERROR, payload: error })
      throw error
    } finally {
      dispatch({ type: ActionTypes.SET_ANALYTICS_LOADING, payload: false })
    }
  }, [dispatch])

  const fetchCandidateStats = useCallback(async (params) => {
    try {
      dispatch({ type: ActionTypes.SET_ANALYTICS_LOADING, payload: true })
      dispatch({ type: ActionTypes.CLEAR_ERROR })
      
      const data = await analyticsService.getCandidateStats(params)
      return data
    } catch (error) {
      dispatch({ type: ActionTypes.SET_ERROR, payload: error })
      throw error
    } finally {
      dispatch({ type: ActionTypes.SET_ANALYTICS_LOADING, payload: false })
    }
  }, [dispatch])

  const fetchMatchDistribution = useCallback(async (params) => {
    try {
      dispatch({ type: ActionTypes.SET_ANALYTICS_LOADING, payload: true })
      dispatch({ type: ActionTypes.CLEAR_ERROR })
      
      const data = await analyticsService.getMatchDistribution(params)
      return data
    } catch (error) {
      dispatch({ type: ActionTypes.SET_ERROR, payload: error })
      throw error
    } finally {
      dispatch({ type: ActionTypes.SET_ANALYTICS_LOADING, payload: false })
    }
  }, [dispatch])

  const fetchAllAnalytics = useCallback(async (params) => {
    try {
      dispatch({ type: ActionTypes.SET_ANALYTICS_LOADING, payload: true })
      dispatch({ type: ActionTypes.CLEAR_ERROR })
      
      const [topSkills, skillTrends, candidateStats, matchDistribution] = await Promise.all([
        analyticsService.getTopSkills(params),
        analyticsService.getSkillTrends(params),
        analyticsService.getCandidateStats(params),
        analyticsService.getMatchDistribution(params)
      ])
      
      const analytics = {
        topSkills,
        skillTrends,
        candidateStats,
        matchDistribution
      }
      
      dispatch({ type: ActionTypes.SET_ANALYTICS, payload: analytics })
      return analytics
    } catch (error) {
      dispatch({ type: ActionTypes.SET_ERROR, payload: error })
      throw error
    } finally {
      dispatch({ type: ActionTypes.SET_ANALYTICS_LOADING, payload: false })
    }
  }, [dispatch])

  return {
    analytics: state.analytics,
    loading: state.loading.analytics,
    error: state.error,
    fetchTopSkills,
    fetchSkillTrends,
    fetchCandidateStats,
    fetchMatchDistribution,
    fetchAllAnalytics
  }
}
