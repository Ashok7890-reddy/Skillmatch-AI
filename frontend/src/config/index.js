/**
 * Application configuration
 * Centralizes access to environment variables with validation and defaults
 */

class ConfigurationError extends Error {
  constructor(message) {
    super(message);
    this.name = 'ConfigurationError';
  }
}

/**
 * Parse boolean environment variable
 */
const parseBoolean = (value, defaultValue = false) => {
  if (value === undefined || value === null) return defaultValue;
  return value === 'true' || value === '1';
};

/**
 * Parse integer environment variable
 */
const parseInteger = (value, defaultValue = 0) => {
  if (value === undefined || value === null) return defaultValue;
  const parsed = parseInt(value, 10);
  return isNaN(parsed) ? defaultValue : parsed;
};

/**
 * Parse array from comma-separated string
 */
const parseArray = (value, defaultValue = []) => {
  if (!value) return defaultValue;
  return value.split(',').map(item => item.trim()).filter(Boolean);
};

/**
 * Application configuration object
 */
const config = {
  // API Configuration
  api: {
    baseUrl: import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000/api',
    timeout: parseInteger(import.meta.env.VITE_API_TIMEOUT, 30000),
  },

  // Application Settings
  app: {
    name: import.meta.env.VITE_APP_NAME || 'SkillMatch AI',
    version: import.meta.env.VITE_APP_VERSION || '1.0.0',
  },

  // Feature Flags
  features: {
    analytics: parseBoolean(import.meta.env.VITE_ENABLE_ANALYTICS, true),
    export: parseBoolean(import.meta.env.VITE_ENABLE_EXPORT, true),
    batchUpload: parseBoolean(import.meta.env.VITE_ENABLE_BATCH_UPLOAD, true),
  },

  // Upload Settings
  upload: {
    maxFileSize: parseInteger(import.meta.env.VITE_MAX_FILE_SIZE, 16777216), // 16MB
    maxBatchSize: parseInteger(import.meta.env.VITE_MAX_BATCH_SIZE, 50),
    allowedFileTypes: parseArray(import.meta.env.VITE_ALLOWED_FILE_TYPES, ['.pdf', '.txt', '.docx']),
  },

  // UI Settings
  ui: {
    resultsPerPage: parseInteger(import.meta.env.VITE_RESULTS_PER_PAGE, 20),
    chartAnimationDuration: parseInteger(import.meta.env.VITE_CHART_ANIMATION_DURATION, 1000),
    toastDuration: parseInteger(import.meta.env.VITE_TOAST_DURATION, 5000),
  },

  // Development Settings
  dev: {
    debugMode: parseBoolean(import.meta.env.VITE_ENABLE_DEBUG_MODE, false),
    mockData: parseBoolean(import.meta.env.VITE_ENABLE_MOCK_DATA, false),
  },

  // Environment
  isDevelopment: import.meta.env.DEV,
  isProduction: import.meta.env.PROD,
  mode: import.meta.env.MODE,
};

/**
 * Validate configuration
 * Throws ConfigurationError if validation fails
 */
export const validateConfig = () => {
  const errors = [];

  // Validate API base URL
  if (!config.api.baseUrl) {
    errors.push('API base URL is required');
  }

  try {
    new URL(config.api.baseUrl);
  } catch (e) {
    errors.push(`Invalid API base URL: ${config.api.baseUrl}`);
  }

  // Validate timeout
  if (config.api.timeout <= 0) {
    errors.push(`API timeout must be positive, got ${config.api.timeout}`);
  }

  // Validate file size
  if (config.upload.maxFileSize <= 0) {
    errors.push(`Max file size must be positive, got ${config.upload.maxFileSize}`);
  }

  // Validate batch size
  if (config.upload.maxBatchSize <= 0) {
    errors.push(`Max batch size must be positive, got ${config.upload.maxBatchSize}`);
  }

  // Validate allowed file types
  if (config.upload.allowedFileTypes.length === 0) {
    errors.push('At least one file type must be allowed');
  }

  // Validate results per page
  if (config.ui.resultsPerPage <= 0) {
    errors.push(`Results per page must be positive, got ${config.ui.resultsPerPage}`);
  }

  if (errors.length > 0) {
    throw new ConfigurationError(
      'Configuration validation failed:\n' + errors.map(e => `  - ${e}`).join('\n')
    );
  }

  return true;
};

/**
 * Get formatted file size string
 */
export const getMaxFileSizeFormatted = () => {
  const bytes = config.upload.maxFileSize;
  const mb = bytes / (1024 * 1024);
  return `${mb.toFixed(0)}MB`;
};

/**
 * Check if a file type is allowed
 */
export const isFileTypeAllowed = (filename) => {
  const extension = filename.toLowerCase().substring(filename.lastIndexOf('.'));
  return config.upload.allowedFileTypes.includes(extension);
};

/**
 * Check if a file size is within limits
 */
export const isFileSizeValid = (fileSize) => {
  return fileSize <= config.upload.maxFileSize;
};

/**
 * Log configuration (for debugging)
 */
export const logConfig = () => {
  if (config.dev.debugMode) {
    console.group('Application Configuration');
    console.log('Environment:', config.mode);
    console.log('API Base URL:', config.api.baseUrl);
    console.log('Features:', config.features);
    console.log('Upload Settings:', config.upload);
    console.groupEnd();
  }
};

// Validate configuration on load
try {
  validateConfig();
  logConfig();
} catch (error) {
  console.error('Configuration Error:', error.message);
  if (config.isProduction) {
    // In production, we might want to show a user-friendly error page
    throw error;
  }
}

export default config;
