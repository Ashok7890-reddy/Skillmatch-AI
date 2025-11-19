import React, { createContext, useContext, useReducer } from 'react'

// Initial state
const initialState = {
  resumes: [],
  jobs: [],
  matches: [],
  analytics: null,
  loading: {
    resumes: false,
    jobs: false,
    matches: false,
    analytics: false
  },
  error: null
}

// Action types
export const ActionTypes = {
  // Resume actions
  SET_RESUMES: 'SET_RESUMES',
  ADD_RESUME: 'ADD_RESUME',
  DELETE_RESUME: 'DELETE_RESUME',
  SET_RESUMES_LOADING: 'SET_RESUMES_LOADING',
  
  // Job actions
  SET_JOBS: 'SET_JOBS',
  ADD_JOB: 'ADD_JOB',
  UPDATE_JOB: 'UPDATE_JOB',
  DELETE_JOB: 'DELETE_JOB',
  SET_JOBS_LOADING: 'SET_JOBS_LOADING',
  
  // Match actions
  SET_MATCHES: 'SET_MATCHES',
  ADD_MATCH: 'ADD_MATCH',
  SET_MATCHES_LOADING: 'SET_MATCHES_LOADING',
  
  // Analytics actions
  SET_ANALYTICS: 'SET_ANALYTICS',
  SET_ANALYTICS_LOADING: 'SET_ANALYTICS_LOADING',
  
  // Error handling
  SET_ERROR: 'SET_ERROR',
  CLEAR_ERROR: 'CLEAR_ERROR'
}

// Reducer function
function appReducer(state, action) {
  switch (action.type) {
    // Resume cases
    case ActionTypes.SET_RESUMES:
      return { ...state, resumes: action.payload }
    
    case ActionTypes.ADD_RESUME:
      return { ...state, resumes: [...state.resumes, action.payload] }
    
    case ActionTypes.DELETE_RESUME:
      return {
        ...state,
        resumes: state.resumes.filter(resume => resume.id !== action.payload)
      }
    
    case ActionTypes.SET_RESUMES_LOADING:
      return {
        ...state,
        loading: { ...state.loading, resumes: action.payload }
      }
    
    // Job cases
    case ActionTypes.SET_JOBS:
      return { ...state, jobs: action.payload }
    
    case ActionTypes.ADD_JOB:
      return { ...state, jobs: [...state.jobs, action.payload] }
    
    case ActionTypes.UPDATE_JOB:
      return {
        ...state,
        jobs: state.jobs.map(job =>
          job.id === action.payload.id ? action.payload : job
        )
      }
    
    case ActionTypes.DELETE_JOB:
      return {
        ...state,
        jobs: state.jobs.filter(job => job.id !== action.payload)
      }
    
    case ActionTypes.SET_JOBS_LOADING:
      return {
        ...state,
        loading: { ...state.loading, jobs: action.payload }
      }
    
    // Match cases
    case ActionTypes.SET_MATCHES:
      return { ...state, matches: action.payload }
    
    case ActionTypes.ADD_MATCH:
      return { ...state, matches: [...state.matches, action.payload] }
    
    case ActionTypes.SET_MATCHES_LOADING:
      return {
        ...state,
        loading: { ...state.loading, matches: action.payload }
      }
    
    // Analytics cases
    case ActionTypes.SET_ANALYTICS:
      return { ...state, analytics: action.payload }
    
    case ActionTypes.SET_ANALYTICS_LOADING:
      return {
        ...state,
        loading: { ...state.loading, analytics: action.payload }
      }
    
    // Error cases
    case ActionTypes.SET_ERROR:
      return { ...state, error: action.payload }
    
    case ActionTypes.CLEAR_ERROR:
      return { ...state, error: null }
    
    default:
      return state
  }
}

// Create context
const AppContext = createContext()

// Provider component
export function AppProvider({ children }) {
  const [state, dispatch] = useReducer(appReducer, initialState)

  return (
    <AppContext.Provider value={{ state, dispatch }}>
      {children}
    </AppContext.Provider>
  )
}

// Custom hook to use the context
export function useAppContext() {
  const context = useContext(AppContext)
  if (!context) {
    throw new Error('useAppContext must be used within an AppProvider')
  }
  return context
}

export default AppContext
