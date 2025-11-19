import React, { useState, useRef } from 'react'
import documentService from '../services/documentService'
import toast from '../utils/toast'

function ResumeUpload({ onUploadComplete }) {
  const [files, setFiles] = useState([])
  const [uploading, setUploading] = useState(false)
  const [dragActive, setDragActive] = useState(false)
  const [uploadProgress, setUploadProgress] = useState({})
  const [errors, setErrors] = useState({})
  const fileInputRef = useRef(null)

  const ALLOWED_TYPES = ['application/pdf', 'text/plain', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document']
  const MAX_FILE_SIZE = 10 * 1024 * 1024 // 10MB

  const validateFile = (file) => {
    if (!ALLOWED_TYPES.includes(file.type)) {
      return 'Invalid file type. Please upload PDF, TXT, or DOCX files.'
    }
    if (file.size > MAX_FILE_SIZE) {
      return 'File size exceeds 10MB limit.'
    }
    return null
  }

  const handleFiles = (newFiles) => {
    const validFiles = []
    const newErrors = {}

    Array.from(newFiles).forEach(file => {
      const error = validateFile(file)
      if (error) {
        newErrors[file.name] = error
        toast.error(`${file.name}: ${error}`)
      } else {
        validFiles.push({
          file,
          id: `${file.name}-${Date.now()}`,
          name: file.name,
          size: file.size,
          status: 'pending'
        })
      }
    })

    if (validFiles.length > 0) {
      toast.info(`${validFiles.length} file${validFiles.length > 1 ? 's' : ''} selected`)
    }

    setFiles(prev => [...prev, ...validFiles])
    setErrors(prev => ({ ...prev, ...newErrors }))
  }

  const handleDrag = (e) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true)
    } else if (e.type === 'dragleave') {
      setDragActive(false)
    }
  }

  const handleDrop = (e) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)

    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      handleFiles(e.dataTransfer.files)
    }
  }

  const handleFileInput = (e) => {
    if (e.target.files && e.target.files.length > 0) {
      handleFiles(e.target.files)
    }
  }

  const removeFile = (fileId) => {
    setFiles(prev => prev.filter(f => f.id !== fileId))
    setUploadProgress(prev => {
      const newProgress = { ...prev }
      delete newProgress[fileId]
      return newProgress
    })
  }

  const uploadFiles = async () => {
    if (files.length === 0) return

    setUploading(true)
    const uploadedFiles = []
    const toastId = toast.loading(`Uploading ${files.filter(f => f.status !== 'uploaded').length} file(s)...`)

    for (const fileItem of files) {
      if (fileItem.status === 'uploaded') continue

      try {
        setUploadProgress(prev => ({ ...prev, [fileItem.id]: 0 }))
        
        const response = await documentService.uploadDocument(fileItem.file, 'resume')
        
        setUploadProgress(prev => ({ ...prev, [fileItem.id]: 100 }))
        setFiles(prev => prev.map(f => 
          f.id === fileItem.id ? { ...f, status: 'uploaded', documentId: response.id } : f
        ))
        
        uploadedFiles.push(response)
      } catch (error) {
        const errorMsg = error.message || 'Upload failed'
        setErrors(prev => ({ 
          ...prev, 
          [fileItem.id]: errorMsg
        }))
        setFiles(prev => prev.map(f => 
          f.id === fileItem.id ? { ...f, status: 'error' } : f
        ))
        toast.error(`${fileItem.name}: ${errorMsg}`)
      }
    }

    setUploading(false)
    
    if (uploadedFiles.length > 0) {
      toast.update(toastId, 'success', `Successfully uploaded ${uploadedFiles.length} file(s)`)
      if (onUploadComplete) {
        onUploadComplete(uploadedFiles)
      }
    } else {
      toast.update(toastId, 'error', 'All uploads failed')
    }
  }

  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 Bytes'
    const k = 1024
    const sizes = ['Bytes', 'KB', 'MB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i]
  }

  return (
    <div className="space-y-4">
      <div
        className={`border-2 border-dashed rounded-lg p-8 text-center transition-colors ${
          dragActive 
            ? 'border-blue-500 bg-blue-50' 
            : 'border-gray-300 hover:border-gray-400'
        }`}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
      >
        <input
          ref={fileInputRef}
          type="file"
          multiple
          accept=".pdf,.txt,.docx"
          onChange={handleFileInput}
          className="hidden"
        />
        
        <div className="space-y-2">
          <svg
            className="mx-auto h-12 w-12 text-gray-400"
            stroke="currentColor"
            fill="none"
            viewBox="0 0 48 48"
            aria-hidden="true"
          >
            <path
              d="M28 8H12a4 4 0 00-4 4v20m32-12v8m0 0v8a4 4 0 01-4 4H12a4 4 0 01-4-4v-4m32-4l-3.172-3.172a4 4 0 00-5.656 0L28 28M8 32l9.172-9.172a4 4 0 015.656 0L28 28m0 0l4 4m4-24h8m-4-4v8m-12 4h.02"
              strokeWidth={2}
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
          <div className="text-gray-600">
            <button
              type="button"
              onClick={() => fileInputRef.current?.click()}
              className="text-blue-600 hover:text-blue-700 font-medium"
            >
              Click to upload
            </button>
            {' '}or drag and drop
          </div>
          <p className="text-xs text-gray-500">
            PDF, TXT, or DOCX files up to 10MB
          </p>
        </div>
      </div>

      {Object.keys(errors).length > 0 && (
        <div className="space-y-1">
          {Object.entries(errors).map(([key, error]) => (
            <div key={key} className="text-sm text-red-600 bg-red-50 p-2 rounded">
              {key.includes('-') ? key.split('-')[0] : key}: {error}
            </div>
          ))}
        </div>
      )}

      {files.length > 0 && (
        <div className="space-y-2">
          <h3 className="text-sm font-medium text-gray-700">
            Selected Files ({files.length})
          </h3>
          <div className="space-y-2">
            {files.map(fileItem => (
              <div
                key={fileItem.id}
                className="flex items-center justify-between p-3 bg-gray-50 rounded-lg"
              >
                <div className="flex-1 min-w-0">
                  <div className="flex items-center space-x-2">
                    <svg
                      className="h-5 w-5 text-gray-400 flex-shrink-0"
                      fill="currentColor"
                      viewBox="0 0 20 20"
                    >
                      <path
                        fillRule="evenodd"
                        d="M4 4a2 2 0 012-2h4.586A2 2 0 0112 2.586L15.414 6A2 2 0 0116 7.414V16a2 2 0 01-2 2H6a2 2 0 01-2-2V4z"
                        clipRule="evenodd"
                      />
                    </svg>
                    <div className="flex-1 min-w-0">
                      <p className="text-sm font-medium text-gray-900 truncate">
                        {fileItem.name}
                      </p>
                      <p className="text-xs text-gray-500">
                        {formatFileSize(fileItem.size)}
                        {fileItem.status === 'uploaded' && (
                          <span className="ml-2 text-green-600">✓ Uploaded</span>
                        )}
                        {fileItem.status === 'error' && (
                          <span className="ml-2 text-red-600">✗ Failed</span>
                        )}
                      </p>
                    </div>
                  </div>
                  
                  {uploadProgress[fileItem.id] !== undefined && 
                   fileItem.status !== 'uploaded' && 
                   fileItem.status !== 'error' && (
                    <div className="mt-2">
                      <div className="w-full bg-gray-200 rounded-full h-1.5">
                        <div
                          className="bg-blue-600 h-1.5 rounded-full transition-all duration-300"
                          style={{ width: `${uploadProgress[fileItem.id]}%` }}
                        />
                      </div>
                    </div>
                  )}
                </div>
                
                <button
                  onClick={() => removeFile(fileItem.id)}
                  disabled={uploading}
                  className="ml-4 text-gray-400 hover:text-red-600 disabled:opacity-50"
                >
                  <svg className="h-5 w-5" fill="currentColor" viewBox="0 0 20 20">
                    <path
                      fillRule="evenodd"
                      d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z"
                      clipRule="evenodd"
                    />
                  </svg>
                </button>
              </div>
            ))}
          </div>
          
          <button
            onClick={uploadFiles}
            disabled={uploading || files.every(f => f.status === 'uploaded')}
            className="w-full mt-4 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors"
          >
            {uploading ? 'Uploading...' : 'Upload Files'}
          </button>
        </div>
      )}
    </div>
  )
}

export default ResumeUpload
