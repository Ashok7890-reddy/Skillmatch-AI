import React from 'react'

/**
 * Reusable Badge component for status indicators
 */
function Badge({ children, variant = 'primary', className = '', ...props }) {
  const variantClasses = {
    primary: 'badge-primary',
    success: 'badge-success',
    warning: 'badge-warning',
    danger: 'badge-danger',
    gray: 'badge-gray',
  }

  const classes = [
    variantClasses[variant] || variantClasses.primary,
    className,
  ].filter(Boolean).join(' ')

  return (
    <span className={classes} {...props}>
      {children}
    </span>
  )
}

export default Badge
