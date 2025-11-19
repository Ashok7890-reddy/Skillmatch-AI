# Error Handling and User Feedback Guide

This document describes the error handling and user feedback implementation in the SkillMatch AI frontend.

## Components

### 1. Error Boundary (`components/ErrorBoundary.jsx`)

A React error boundary component that catches JavaScript errors anywhere in the component tree.

**Features:**
- Catches and displays component errors gracefully
- Shows user-friendly error messages
- Provides retry functionality
- Logs errors for debugging (console in dev, external service in production)
- Shows detailed error information in development mode

**Usage:**
```jsx
import ErrorBoundary from './components/ErrorBoundary'

<ErrorBoundary>
  <YourApp />
</ErrorBoundary>
```

The ErrorBoundary is already wrapped around the entire app in `App.jsx`.

### 2. Toast Notifications (`utils/toast.js`)

A utility module for displaying toast notifications using react-toastify.

**Available Functions:**
- `showSuccess(message, options)` - Success notifications
- `showError(message, options)` - Error notifications
- `showInfo(message, options)` - Info notifications
- `showWarning(message, options)` - Warning notifications
- `showLoading(message, options)` - Loading notifications (returns toast ID)
- `updateToast(toastId, type, message, options)` - Update existing toast
- `dismissToast(toastId)` - Dismiss specific toast
- `dismissAllToasts()` - Dismiss all toasts
- `handleApiError(error)` - Helper for API errors

**Usage Examples:**
```javascript
import toast from '../utils/toast'

// Simple success message
toast.success('File uploaded successfully!')

// Error message
toast.error('Failed to upload file')

// Loading with update
const toastId = toast.loading('Uploading...')
// ... do work ...
toast.update(toastId, 'success', 'Upload complete!')

// Handle API errors
try {
  await api.call()
} catch (error) {
  toast.handleApiError(error)
}
```

### 3. Form Validation

#### Validation Utilities (`utils/validation.js`)

Provides reusable validation functions and helpers.

**Available Validators:**
- `required(value, fieldName)` - Required field validation
- `minLength(value, min, fieldName)` - Minimum length validation
- `maxLength(value, max, fieldName)` - Maximum length validation
- `email(value, fieldName)` - Email format validation
- `url(value, fieldName)` - URL format validation
- `number(value, fieldName)` - Number validation
- `min(value, min, fieldName)` - Minimum value validation
- `max(value, max, fieldName)` - Maximum value validation
- `pattern(value, pattern, message)` - Regex pattern validation
- `fileType(file, allowedTypes, fieldName)` - File type validation
- `fileSize(file, maxSize, fieldName)` - File size validation

**Helper Functions:**
- `validateField(value, rules)` - Validate single field with multiple rules
- `validateForm(formData, validationRules)` - Validate entire form
- `isFormValid(errors)` - Check if form has errors
- `getInputClasses(hasError, isTouched, baseClasses)` - Get CSS classes for inputs

#### Form Components

**FormInput** (`components/ui/FormInput.jsx`)
- Text input with validation feedback
- Shows success/error indicators
- Displays inline error messages
- Supports help text

**FormTextarea** (`components/ui/FormTextarea.jsx`)
- Textarea with validation feedback
- Character count display
- Min/max length indicators
- Visual feedback for validation state

**FormSelect** (`components/ui/FormSelect.jsx`)
- Select dropdown with validation
- Success/error indicators
- Inline error messages
- Support for disabled options

**Usage Example:**
```jsx
import { FormInput, FormTextarea } from './components/ui'

<FormInput
  label="Email"
  name="email"
  type="email"
  value={formData.email}
  onChange={handleChange}
  onBlur={handleBlur}
  error={errors.email}
  touched={touched.email}
  required
  placeholder="Enter your email"
/>

<FormTextarea
  label="Description"
  name="description"
  value={formData.description}
  onChange={handleChange}
  onBlur={handleBlur}
  error={errors.description}
  touched={touched.description}
  required
  rows={6}
  showCharCount
  minLength={50}
  maxLength={500}
/>
```

## Integration Examples

### Component with Toast Notifications

```jsx
import toast from '../utils/toast'

const MyComponent = () => {
  const handleSubmit = async () => {
    const toastId = toast.loading('Processing...')
    
    try {
      const result = await api.submit()
      toast.update(toastId, 'success', 'Submitted successfully!')
    } catch (error) {
      toast.update(toastId, 'error', error.message)
    }
  }
  
  return <button onClick={handleSubmit}>Submit</button>
}
```

### Form with Validation

```jsx
import { useState } from 'react'
import { FormInput } from './components/ui'
import { validators, validateField } from './utils/validation'
import toast from './utils/toast'

const MyForm = () => {
  const [formData, setFormData] = useState({ email: '' })
  const [errors, setErrors] = useState({})
  const [touched, setTouched] = useState({})
  
  const handleChange = (e) => {
    const { name, value } = e.target
    setFormData(prev => ({ ...prev, [name]: value }))
    
    // Clear error on change
    if (errors[name]) {
      setErrors(prev => ({ ...prev, [name]: '' }))
    }
  }
  
  const handleBlur = (e) => {
    const { name, value } = e.target
    setTouched(prev => ({ ...prev, [name]: true }))
    
    // Validate on blur
    const error = validateField(value, [
      { validator: validators.required, params: ['Email'] },
      { validator: validators.email, params: ['Email'] }
    ])
    
    if (error) {
      setErrors(prev => ({ ...prev, [name]: error }))
    }
  }
  
  const handleSubmit = (e) => {
    e.preventDefault()
    
    if (Object.keys(errors).length > 0) {
      toast.error('Please fix validation errors')
      return
    }
    
    toast.success('Form submitted!')
  }
  
  return (
    <form onSubmit={handleSubmit}>
      <FormInput
        label="Email"
        name="email"
        type="email"
        value={formData.email}
        onChange={handleChange}
        onBlur={handleBlur}
        error={errors.email}
        touched={touched.email}
        required
      />
      <button type="submit">Submit</button>
    </form>
  )
}
```

## Best Practices

1. **Toast Notifications:**
   - Use success toasts for completed actions
   - Use error toasts for failures
   - Use info toasts for processing status
   - Use loading toasts for long operations and update them when complete

2. **Form Validation:**
   - Validate on blur for better UX
   - Clear errors when user starts typing
   - Show validation state with visual indicators
   - Provide helpful error messages

3. **Error Boundary:**
   - Already configured at app level
   - Catches all unhandled component errors
   - Provides fallback UI with retry option

4. **API Error Handling:**
   - Use `toast.handleApiError(error)` for consistent error display
   - Extract error messages from API response structure
   - Provide fallback messages for unexpected errors

## Configuration

### Toast Configuration

Toast settings can be customized in `App.jsx`:

```jsx
<ToastContainer
  position="top-right"
  autoClose={3000}
  hideProgressBar={false}
  newestOnTop={false}
  closeOnClick
  rtl={false}
  pauseOnFocusLoss
  draggable
  pauseOnHover
  theme="light"
/>
```

### Validation Rules

Custom validation rules can be added to `utils/validation.js`:

```javascript
export const validators = {
  // ... existing validators
  
  customRule: (value, param, fieldName) => {
    if (/* validation logic */) {
      return `${fieldName} validation failed`
    }
    return null
  }
}
```

## Accessibility

All components follow accessibility best practices:
- Proper ARIA labels and roles
- Error messages linked to inputs via `aria-describedby`
- Invalid state indicated with `aria-invalid`
- Live regions for dynamic content (`aria-live`)
- Keyboard navigation support

## Requirements Satisfied

This implementation satisfies the following requirements from the spec:

- **Requirement 8.1**: Graceful error handling with user-friendly messages
- **Requirement 8.2**: Error feedback when processing fails
- **Requirement 8.3**: Timeout handling with helpful messages
- **Requirement 8.4**: Error logging for debugging
