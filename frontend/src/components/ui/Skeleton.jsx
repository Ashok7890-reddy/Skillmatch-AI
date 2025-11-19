import React from 'react'

/**
 * Reusable Skeleton loading component
 */
function Skeleton({ variant = 'text', className = '', ...props }) {
  const variantClasses = {
    text: 'skeleton-text',
    title: 'skeleton-title',
    avatar: 'skeleton-avatar',
    card: 'skeleton-card',
  }

  const classes = [
    variantClasses[variant] || 'skeleton',
    className,
  ].filter(Boolean).join(' ')

  return <div className={classes} aria-hidden="true" {...props} />
}

/**
 * Skeleton Card for loading states
 */
function SkeletonCard() {
  return (
    <div className="card p-6 space-y-4">
      <div className="flex items-center space-x-4">
        <Skeleton variant="avatar" />
        <div className="flex-1 space-y-2">
          <Skeleton variant="title" />
          <Skeleton variant="text" className="w-1/2" />
        </div>
      </div>
      <Skeleton variant="text" />
      <Skeleton variant="text" className="w-5/6" />
    </div>
  )
}

/**
 * Skeleton List for loading states
 */
function SkeletonList({ count = 3 }) {
  return (
    <div className="space-y-4">
      {Array.from({ length: count }).map((_, index) => (
        <SkeletonCard key={index} />
      ))}
    </div>
  )
}

Skeleton.Card = SkeletonCard
Skeleton.List = SkeletonList

export default Skeleton
