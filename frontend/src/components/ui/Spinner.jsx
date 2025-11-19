import React from 'react'

/**
 * Reusable Loading Spinner component
 */
function Spinner({ size = 'md', color = 'primary', className = '', ...props }) {
  const sizeClasses = {
    sm: 'spinner-sm',
    md: 'spinner-md',
    lg: 'spinner-lg',
  }

  const colorClasses = {
    primary: 'border-primary-600',
    white: 'border-white',
    gray: 'border-gray-600',
  }

  const classes = [
    sizeClasses[size] || sizeClasses.md,
    colorClasses[color] || colorClasses.primary,
    className,
  ].filter(Boolean).join(' ')

  return (
    <div
      className={classes}
      role="status"
      aria-label="Loading"
      {...props}
    >
      <span className="sr-only">Loading...</span>
    </div>
  )
}

export default Spinner
