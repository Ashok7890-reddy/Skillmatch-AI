/**
 * Form validation utilities
 */

// Common validation rules
export const validators = {
  required: (value, fieldName = 'This field') => {
    if (!value || (typeof value === 'string' && !value.trim())) {
      return `${fieldName} is required`
    }
    return null
  },

  minLength: (value, min, fieldName = 'This field') => {
    if (value && value.length < min) {
      return `${fieldName} must be at least ${min} characters`
    }
    return null
  },

  maxLength: (value, max, fieldName = 'This field') => {
    if (value && value.length > max) {
      return `${fieldName} must not exceed ${max} characters`
    }
    return null
  },

  email: (value, fieldName = 'Email') => {
    if (value && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value)) {
      return `${fieldName} must be a valid email address`
    }
    return null
  },

  url: (value, fieldName = 'URL') => {
    if (value) {
      try {
        new URL(value)
      } catch {
        return `${fieldName} must be a valid URL`
      }
    }
    return null
  },

  number: (value, fieldName = 'This field') => {
    if (value && isNaN(Number(value))) {
      return `${fieldName} must be a number`
    }
    return null
  },

  min: (value, min, fieldName = 'This field') => {
    if (value && Number(value) < min) {
      return `${fieldName} must be at least ${min}`
    }
    return null
  },

  max: (value, max, fieldName = 'This field') => {
    if (value && Number(value) > max) {
      return `${fieldName} must not exceed ${max}`
    }
    return null
  },

  pattern: (value, pattern, message) => {
    if (value && !pattern.test(value)) {
      return message || 'Invalid format'
    }
    return null
  },

  fileType: (file, allowedTypes, fieldName = 'File') => {
    if (file && !allowedTypes.includes(file.type)) {
      return `${fieldName} must be one of: ${allowedTypes.join(', ')}`
    }
    return null
  },

  fileSize: (file, maxSize, fieldName = 'File') => {
    if (file && file.size > maxSize) {
      const maxSizeMB = (maxSize / (1024 * 1024)).toFixed(2)
      return `${fieldName} size must not exceed ${maxSizeMB}MB`
    }
    return null
  }
}

/**
 * Validate a single field with multiple rules
 * @param {*} value - The value to validate
 * @param {Array} rules - Array of validation rule objects
 * @returns {string|null} - Error message or null if valid
 */
export const validateField = (value, rules = []) => {
  for (const rule of rules) {
    const error = rule.validator(value, ...rule.params)
    if (error) {
      return error
    }
  }
  return null
}

/**
 * Validate an entire form
 * @param {Object} formData - The form data object
 * @param {Object} validationRules - Object mapping field names to validation rules
 * @returns {Object} - Object with field names as keys and error messages as values
 */
export const validateForm = (formData, validationRules) => {
  const errors = {}
  
  Object.keys(validationRules).forEach(fieldName => {
    const rules = validationRules[fieldName]
    const value = formData[fieldName]
    const error = validateField(value, rules)
    
    if (error) {
      errors[fieldName] = error
    }
  })
  
  return errors
}

/**
 * Check if form has any errors
 * @param {Object} errors - Errors object
 * @returns {boolean} - True if form is valid (no errors)
 */
export const isFormValid = (errors) => {
  return Object.keys(errors).length === 0
}

/**
 * Get CSS classes for input based on validation state
 * @param {boolean} hasError - Whether the field has an error
 * @param {boolean} isTouched - Whether the field has been touched
 * @returns {string} - CSS classes
 */
export const getInputClasses = (hasError, isTouched, baseClasses = '') => {
  const base = baseClasses || 'w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent'
  
  if (hasError && isTouched) {
    return `${base} border-red-500 focus:ring-red-500`
  }
  
  if (isTouched && !hasError) {
    return `${base} border-green-500`
  }
  
  return `${base} border-gray-300`
}

export default {
  validators,
  validateField,
  validateForm,
  isFormValid,
  getInputClasses
}
