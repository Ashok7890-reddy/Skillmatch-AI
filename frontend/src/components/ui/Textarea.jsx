import React from 'react'

/**
 * Reusable Textarea component with label and error support
 */
function Textarea({
  label,
  error,
  className = '',
  id,
  rows = 4,
  ...props
}) {
  const textareaId = id || `textarea-${Math.random().toString(36).substr(2, 9)}`
  const textareaClass = error ? 'input-error' : 'textarea'

  return (
    <div className="w-full">
      {label && (
        <label htmlFor={textareaId} className="label">
          {label}
        </label>
      )}
      <textarea
        id={textareaId}
        rows={rows}
        className={`${textareaClass} ${className}`}
        aria-invalid={error ? 'true' : 'false'}
        aria-describedby={error ? `${textareaId}-error` : undefined}
        {...props}
      />
      {error && (
        <p id={`${textareaId}-error`} className="error-text" role="alert">
          {error}
        </p>
      )}
    </div>
  )
}

export default Textarea
