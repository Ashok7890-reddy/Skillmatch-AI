import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import toast from '../utils/toast'
import FormInput from './ui/FormInput'
import FormTextarea from './ui/FormTextarea'

/**
 * JobForm component for creating and editing job descriptions
 */
function JobForm({ job = null, onSubmit, loading = false }) {
  const navigate = useNavigate()
  const [formData, setFormData] = useState({
    title: '',
    company: '',
    description: ''
  })
  const [errors, setErrors] = useState({})
  const [showSuccess, setShowSuccess] = useState(false)
  const [touched, setTouched] = useState({})

  const isEditMode = !!job

  // Populate form when editing
  useEffect(() => {
    if (job) {
      setFormData({
        title: job.title || '',
        company: job.company || '',
        description: job.description || ''
      })
    }
  }, [job])

  // Validation rules
  const validateField = (name, value) => {
    switch (name) {
      case 'title':
        if (!value.trim()) {
          return 'Job title is required'
        }
        if (value.trim().length < 3) {
          return 'Job title must be at least 3 characters'
        }
        return ''
      
      case 'company':
        if (!value.trim()) {
          return 'Company name is required'
        }
        return ''
      
      case 'description':
        if (!value.trim()) {
          return 'Job description is required'
        }
        if (value.trim().length < 50) {
          return 'Job description must be at least 50 characters'
        }
        return ''
      
      default:
        return ''
    }
  }

  const validateForm = () => {
    const newErrors = {}
    Object.keys(formData).forEach(key => {
      const error = validateField(key, formData[key])
      if (error) {
        newErrors[key] = error
      }
    })
    setErrors(newErrors)
    return Object.keys(newErrors).length === 0
  }

  const handleChange = (e) => {
    const { name, value } = e.target
    setFormData(prev => ({
      ...prev,
      [name]: value
    }))

    // Clear error when user starts typing
    if (errors[name]) {
      setErrors(prev => ({
        ...prev,
        [name]: ''
      }))
    }
  }

  const handleBlur = (e) => {
    const { name, value } = e.target
    setTouched(prev => ({
      ...prev,
      [name]: true
    }))

    const error = validateField(name, value)
    if (error) {
      setErrors(prev => ({
        ...prev,
        [name]: error
      }))
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    
    // Mark all fields as touched
    setTouched({
      title: true,
      company: true,
      description: true
    })

    if (!validateForm()) {
      toast.error('Please fix the validation errors before submitting')
      return
    }

    try {
      await onSubmit(formData)
      setShowSuccess(true)
      const successMsg = `Job ${isEditMode ? 'updated' : 'created'} successfully!`
      toast.success(successMsg)
      
      // Hide success message and navigate after 2 seconds
      setTimeout(() => {
        setShowSuccess(false)
        navigate('/jobs')
      }, 2000)
    } catch (error) {
      console.error('Error submitting form:', error)
      toast.handleApiError(error)
    }
  }

  const handleCancel = () => {
    navigate('/jobs')
  }

  const getCharacterCount = (text) => {
    return text.length
  }

  return (
    <div className="max-w-3xl mx-auto">
      {/* Success Message */}
      {showSuccess && (
        <div className="mb-6 p-4 bg-green-50 border border-green-200 rounded-lg flex items-center space-x-3">
          <svg className="w-6 h-6 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
          </svg>
          <span className="text-green-800 font-medium">
            Job {isEditMode ? 'updated' : 'created'} successfully! Redirecting...
          </span>
        </div>
      )}

      <form onSubmit={handleSubmit} className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="p-6 space-y-6">
          {/* Form Header */}
          <div>
            <h2 className="text-2xl font-bold text-gray-900">
              {isEditMode ? 'Edit Job Description' : 'Create New Job'}
            </h2>
            <p className="mt-1 text-sm text-gray-600">
              {isEditMode
                ? 'Update the job details below'
                : 'Fill in the details to create a new job posting'}
            </p>
          </div>

          {/* Job Title */}
          <FormInput
            label="Job Title"
            name="title"
            value={formData.title}
            onChange={handleChange}
            onBlur={handleBlur}
            error={errors.title}
            touched={touched.title}
            required
            placeholder="e.g., Senior Software Engineer"
            disabled={loading}
          />

          {/* Company Name */}
          <FormInput
            label="Company Name"
            name="company"
            value={formData.company}
            onChange={handleChange}
            onBlur={handleBlur}
            error={errors.company}
            touched={touched.company}
            required
            placeholder="e.g., Tech Corp Inc."
            disabled={loading}
          />

          {/* Job Description */}
          <FormTextarea
            label="Job Description"
            name="description"
            value={formData.description}
            onChange={handleChange}
            onBlur={handleBlur}
            error={errors.description}
            touched={touched.description}
            required
            rows={12}
            placeholder="Enter the full job description including responsibilities, requirements, and qualifications..."
            disabled={loading}
            showCharCount
            minLength={50}
          />

          {/* Help Text */}
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
            <div className="flex">
              <svg className="w-5 h-5 text-blue-600 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
                />
              </svg>
              <div className="ml-3">
                <h3 className="text-sm font-medium text-blue-800">Tips for better matching</h3>
                <div className="mt-2 text-sm text-blue-700">
                  <ul className="list-disc list-inside space-y-1">
                    <li>Include specific technical skills and tools required</li>
                    <li>Mention years of experience and education requirements</li>
                    <li>List both required and preferred qualifications</li>
                    <li>Be clear about responsibilities and expectations</li>
                  </ul>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Form Actions */}
        <div className="px-6 py-4 bg-gray-50 border-t border-gray-200 rounded-b-lg flex items-center justify-end space-x-3">
          <button
            type="button"
            onClick={handleCancel}
            disabled={loading}
            className="px-4 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-100 transition-colors font-medium disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Cancel
          </button>
          <button
            type="submit"
            disabled={loading}
            className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors font-medium disabled:opacity-50 disabled:cursor-not-allowed flex items-center space-x-2"
          >
            {loading ? (
              <>
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                <span>Saving...</span>
              </>
            ) : (
              <span>{isEditMode ? 'Update Job' : 'Create Job'}</span>
            )}
          </button>
        </div>
      </form>
    </div>
  )
}

export default JobForm
