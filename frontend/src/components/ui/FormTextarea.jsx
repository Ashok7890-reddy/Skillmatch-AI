import React from 'react'
import { getInputClasses } from '../../utils/validation'

/**
 * Reusable form textarea component with validation feedback
 */
function FormTextarea({
  label,
  name,
  value,
  onChange,
  onBlur,
  error,
  touched,
  required = false,
  placeholder = '',
  disabled = false,
  helpText = '',
  rows = 4,
  showCharCount = false,
  maxLength,
  minLength,
  className = '',
  ...props
}) {
  const hasError = error && touched
  const inputClasses = getInputClasses(hasError, touched)
  const charCount = value ? value.length : 0

  const getCharCountColor = () => {
    if (minLength && charCount < minLength) {
      return 'text-red-600'
    }
    if (maxLength && charCount > maxLength * 0.9) {
      return 'text-orange-600'
    }
    return 'text-gray-500'
  }

  return (
    <div className={className}>
      {label && (
        <label
          htmlFor={name}
          className="block text-sm font-medium text-gray-700 mb-2"
        >
          {label}
          {required && <span className="text-red-500 ml-1">*</span>}
        </label>
      )}
      
      <div className="relative">
        <textarea
          id={name}
          name={name}
          value={value}
          onChange={onChange}
          onBlur={onBlur}
          rows={rows}
          className={`${inputClasses} resize-y`}
          placeholder={placeholder}
          disabled={disabled}
          maxLength={maxLength}
          aria-invalid={hasError}
          aria-describedby={hasError ? `${name}-error` : helpText ? `${name}-help` : undefined}
          {...props}
        />
      </div>
      
      <div className="mt-1 flex items-center justify-between">
        <div className="flex-1">
          {/* Error message */}
          {hasError && (
            <p
              id={`${name}-error`}
              className="text-sm text-red-600 flex items-start"
              role="alert"
            >
              <svg
                className="h-4 w-4 mr-1 mt-0.5 flex-shrink-0"
                fill="currentColor"
                viewBox="0 0 20 20"
                aria-hidden="true"
              >
                <path
                  fillRule="evenodd"
                  d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z"
                  clipRule="evenodd"
                />
              </svg>
              {error}
            </p>
          )}
          
          {/* Help text */}
          {helpText && !hasError && (
            <p
              id={`${name}-help`}
              className="text-sm text-gray-500"
            >
              {helpText}
            </p>
          )}
        </div>
        
        {/* Character count */}
        {showCharCount && (
          <p className={`text-sm ${getCharCountColor()} ml-2 flex-shrink-0`}>
            {charCount}
            {maxLength && ` / ${maxLength}`}
            {minLength && charCount < minLength && ` (min ${minLength})`}
          </p>
        )}
      </div>
    </div>
  )
}

export default FormTextarea
