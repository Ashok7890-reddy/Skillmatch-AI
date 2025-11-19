# Frontend Configuration Guide

## Overview

The SkillMatch AI frontend uses Vite's environment variable system for configuration. All environment variables must be prefixed with `VITE_` to be exposed to the client-side code.

## Configuration Files

- `.env.example` - Template for development environment variables
- `.env.production.example` - Template for production environment variables
- `.env.development` - Local development configuration (not tracked by git)
- `src/config/index.js` - Configuration module with validation

## Setup Instructions

### Development Environment

1. Copy the example environment file:
   ```bash
   cp .env.example .env.development
   ```

2. Edit `.env.development` and update values as needed:
   ```bash
   # Minimum required changes
   VITE_API_BASE_URL=http://localhost:5000/api
   ```

3. Start the development server:
   ```bash
   npm run dev
   ```

### Production Environment

1. Copy the production example file:
   ```bash
   cp .env.production.example .env.production
   ```

2. **Important**: Update production-specific values:
   ```bash
   # REQUIRED changes for production
   VITE_API_BASE_URL=https://api.yourdomain.com/api
   VITE_ENABLE_DEBUG_MODE=false
   ```

3. Build for production:
   ```bash
   npm run build:prod
   ```

## Configuration Categories

### API Configuration
- `VITE_API_BASE_URL` - Backend API base URL
  - Development: `http://localhost:5000/api`
  - Production: `https://api.yourdomain.com/api`
- `VITE_API_TIMEOUT` - API request timeout in milliseconds (default: 30000)

### Application Settings
- `VITE_APP_NAME` - Application display name
- `VITE_APP_VERSION` - Application version

### Feature Flags
- `VITE_ENABLE_ANALYTICS` - Enable analytics dashboard (`true`/`false`)
- `VITE_ENABLE_EXPORT` - Enable export functionality (`true`/`false`)
- `VITE_ENABLE_BATCH_UPLOAD` - Enable batch upload (`true`/`false`)

### Upload Settings
- `VITE_MAX_FILE_SIZE` - Maximum file size in bytes (default: 16777216 = 16MB)
- `VITE_MAX_BATCH_SIZE` - Maximum number of files in batch (default: 50)
- `VITE_ALLOWED_FILE_TYPES` - Comma-separated list of allowed extensions (default: `.pdf,.txt,.docx`)

### UI Settings
- `VITE_RESULTS_PER_PAGE` - Number of results per page (default: 20)
- `VITE_CHART_ANIMATION_DURATION` - Chart animation duration in ms (default: 1000)
- `VITE_TOAST_DURATION` - Toast notification duration in ms (default: 5000)

### Development Settings
- `VITE_ENABLE_DEBUG_MODE` - Enable debug logging (`true`/`false`)
- `VITE_ENABLE_MOCK_DATA` - Use mock data instead of API (`true`/`false`)

## Usage in Code

### Import Configuration

```javascript
import config from '@config';

// Access configuration values
const apiUrl = config.api.baseUrl;
const maxFileSize = config.upload.maxFileSize;
const isAnalyticsEnabled = config.features.analytics;
```

### Configuration Structure

```javascript
{
  api: {
    baseUrl: string,
    timeout: number
  },
  app: {
    name: string,
    version: string
  },
  features: {
    analytics: boolean,
    export: boolean,
    batchUpload: boolean
  },
  upload: {
    maxFileSize: number,
    maxBatchSize: number,
    allowedFileTypes: string[]
  },
  ui: {
    resultsPerPage: number,
    chartAnimationDuration: number,
    toastDuration: number
  },
  dev: {
    debugMode: boolean,
    mockData: boolean
  },
  isDevelopment: boolean,
  isProduction: boolean,
  mode: string
}
```

### Helper Functions

```javascript
import { 
  validateConfig, 
  getMaxFileSizeFormatted, 
  isFileTypeAllowed,
  isFileSizeValid 
} from '@config';

// Validate configuration
try {
  validateConfig();
} catch (error) {
  console.error('Config error:', error.message);
}

// Get formatted file size
const maxSize = getMaxFileSizeFormatted(); // "16MB"

// Check file type
const isValid = isFileTypeAllowed('resume.pdf'); // true

// Check file size
const sizeOk = isFileSizeValid(1024 * 1024); // true if < max
```

## Build Scripts

### Available Scripts

```bash
# Development
npm run dev              # Start dev server with development config

# Build
npm run build            # Build for production
npm run build:dev        # Build with development config
npm run build:prod       # Build with production config

# Preview
npm run preview          # Preview production build
npm run preview:prod     # Preview with production config
```

### Build Modes

Vite supports different build modes:

- **development** - Uses `.env.development`, includes source maps, no minification
- **production** - Uses `.env.production`, minified, optimized

## Path Aliases

The configuration includes path aliases for cleaner imports:

```javascript
// Instead of: import Button from '../../../components/Button'
import Button from '@components/Button';

// Available aliases:
import Component from '@components/Component';
import Page from '@pages/Page';
import api from '@services/api';
import helper from '@utils/helper';
import config from '@config';
```

## Configuration Validation

The configuration system includes automatic validation on load:

### Validation Rules

1. **API base URL** must be a valid URL
2. **API timeout** must be positive
3. **Max file size** must be positive
4. **Max batch size** must be positive
5. **Allowed file types** must not be empty
6. **Results per page** must be positive

### Validation Errors

If validation fails, you'll see an error in the console:

```
Configuration Error: Configuration validation failed:
  - Invalid API base URL: invalid-url
  - Max file size must be positive, got -1
```

Fix the issues in your `.env` file and restart the dev server.

## Environment-Specific Behavior

### Development Mode

- Debug logging enabled
- Detailed error messages
- Source maps included
- Hot module replacement
- API proxy configured

### Production Mode

- Debug logging disabled
- Minified code
- Optimized bundles
- Code splitting
- No source maps (unless configured)

## Security Best Practices

1. **Never commit `.env` files** - They may contain sensitive information
2. **Use environment-specific URLs** - Don't use localhost in production
3. **Disable debug mode in production** - Prevents information leakage
4. **Validate API responses** - Don't trust client-side validation alone
5. **Use HTTPS in production** - Always use secure connections
6. **Limit file sizes** - Prevent client-side DoS
7. **Sanitize user inputs** - Prevent XSS attacks
8. **Review CORS settings** - Ensure backend allows your domain

## Troubleshooting

### Environment Variables Not Loading

If environment variables aren't working:

1. Ensure variables are prefixed with `VITE_`
2. Restart the dev server after changing `.env` files
3. Check the file is named correctly (`.env.development` or `.env.production`)
4. Verify the file is in the `frontend` directory

### API Connection Issues

If API requests fail:

1. Verify `VITE_API_BASE_URL` is correct
2. Check backend server is running
3. Verify CORS is configured on backend
4. Check browser console for errors
5. Test API endpoint directly (e.g., with curl)

### Build Issues

If build fails:

1. Check all environment variables are valid
2. Verify Node.js version is compatible
3. Clear node_modules and reinstall: `npm ci`
4. Check for TypeScript/ESLint errors

### File Upload Issues

If file uploads fail:

1. Verify `VITE_MAX_FILE_SIZE` matches backend limit
2. Check `VITE_ALLOWED_FILE_TYPES` includes the file extension
3. Verify backend is configured to accept uploads
4. Check browser console for validation errors

## Environment Variables Reference

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| VITE_API_BASE_URL | string | http://localhost:5000/api | Backend API URL |
| VITE_API_TIMEOUT | number | 30000 | Request timeout (ms) |
| VITE_APP_NAME | string | SkillMatch AI | App display name |
| VITE_APP_VERSION | string | 1.0.0 | App version |
| VITE_ENABLE_ANALYTICS | boolean | true | Enable analytics |
| VITE_ENABLE_EXPORT | boolean | true | Enable exports |
| VITE_ENABLE_BATCH_UPLOAD | boolean | true | Enable batch upload |
| VITE_MAX_FILE_SIZE | number | 16777216 | Max file size (bytes) |
| VITE_MAX_BATCH_SIZE | number | 50 | Max files per batch |
| VITE_ALLOWED_FILE_TYPES | string | .pdf,.txt,.docx | Allowed file types |
| VITE_RESULTS_PER_PAGE | number | 20 | Results per page |
| VITE_CHART_ANIMATION_DURATION | number | 1000 | Chart animation (ms) |
| VITE_TOAST_DURATION | number | 5000 | Toast duration (ms) |
| VITE_ENABLE_DEBUG_MODE | boolean | false | Enable debug mode |
| VITE_ENABLE_MOCK_DATA | boolean | false | Use mock data |

## Example Usage

### File Upload Validation

```javascript
import config, { isFileTypeAllowed, isFileSizeValid, getMaxFileSizeFormatted } from '@config';

function validateFile(file) {
  if (!isFileTypeAllowed(file.name)) {
    return `File type not allowed. Allowed types: ${config.upload.allowedFileTypes.join(', ')}`;
  }
  
  if (!isFileSizeValid(file.size)) {
    return `File too large. Maximum size: ${getMaxFileSizeFormatted()}`;
  }
  
  return null; // Valid
}
```

### Feature Flags

```javascript
import config from '@config';

function Dashboard() {
  return (
    <div>
      {config.features.analytics && <AnalyticsSection />}
      {config.features.export && <ExportButton />}
    </div>
  );
}
```

### API Configuration

```javascript
import axios from 'axios';
import config from '@config';

const api = axios.create({
  baseURL: config.api.baseUrl,
  timeout: config.api.timeout,
  headers: {
    'Content-Type': 'application/json',
  },
});
```

For more examples, see the source code in `src/services/api.js`.
