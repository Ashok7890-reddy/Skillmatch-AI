import { toast } from 'react-toastify'

// Toast configuration defaults
const defaultOptions = {
  position: 'top-right',
  autoClose: 3000,
  hideProgressBar: false,
  closeOnClick: true,
  pauseOnHover: true,
  draggable: true,
}

// Success toast
export const showSuccess = (message, options = {}) => {
  toast.success(message, { ...defaultOptions, ...options })
}

// Error toast
export const showError = (message, options = {}) => {
  toast.error(message, { 
    ...defaultOptions, 
    autoClose: 5000, // Errors stay longer
    ...options 
  })
}

// Info toast
export const showInfo = (message, options = {}) => {
  toast.info(message, { ...defaultOptions, ...options })
}

// Warning toast
export const showWarning = (message, options = {}) => {
  toast.warning(message, { ...defaultOptions, ...options })
}

// Loading toast (for processing status)
export const showLoading = (message, options = {}) => {
  return toast.loading(message, { 
    ...defaultOptions,
    autoClose: false,
    closeButton: false,
    ...options 
  })
}

// Update existing toast (useful for loading -> success/error)
export const updateToast = (toastId, type, message, options = {}) => {
  toast.update(toastId, {
    render: message,
    type: type,
    isLoading: false,
    autoClose: 3000,
    closeButton: true,
    ...options
  })
}

// Dismiss specific toast
export const dismissToast = (toastId) => {
  toast.dismiss(toastId)
}

// Dismiss all toasts
export const dismissAllToasts = () => {
  toast.dismiss()
}

// Helper to handle API errors
export const handleApiError = (error) => {
  const message = error.response?.data?.error?.message 
    || error.message 
    || 'An unexpected error occurred'
  
  showError(message)
}

export default {
  success: showSuccess,
  error: showError,
  info: showInfo,
  warning: showWarning,
  loading: showLoading,
  update: updateToast,
  dismiss: dismissToast,
  dismissAll: dismissAllToasts,
  handleApiError
}
