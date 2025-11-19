# Backend Configuration Guide

## Overview

The SkillMatch AI backend uses environment variables for configuration management. This allows for flexible deployment across different environments (development, production, testing) without code changes.

## Configuration Files

- `.env.example` - Template for development environment variables
- `.env.production.example` - Template for production environment variables
- `config.py` - Configuration classes and validation logic

## Setup Instructions

### Development Environment

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and update values as needed:
   ```bash
   # Minimum required changes
   SECRET_KEY=your-random-secret-key-here
   DATABASE_URL=sqlite:///skillmatch.db
   ```

3. The application will automatically use development configuration when `FLASK_ENV=development`

### Production Environment

1. Copy the production example file:
   ```bash
   cp .env.production.example .env
   ```

2. **Important**: Update all production-specific values:
   ```bash
   # REQUIRED changes for production
   SECRET_KEY=<generate-a-secure-random-string>
   DATABASE_URL=postgresql://user:password@host:5432/database
   REDIS_URL=redis://localhost:6379/0
   CORS_ORIGINS=https://yourdomain.com
   ```

3. Set the environment:
   ```bash
   export FLASK_ENV=production
   ```

## Configuration Categories

### Flask Settings
- `FLASK_APP` - Application entry point (default: `app.py`)
- `FLASK_ENV` - Environment mode (`development`, `production`, `testing`)
- `SECRET_KEY` - Secret key for session management (MUST change in production)

### Database Settings
- `DATABASE_URL` - Database connection string
  - SQLite: `sqlite:///skillmatch.db`
  - PostgreSQL: `postgresql://user:password@localhost:5432/skillmatch`
  - MySQL: `mysql://user:password@localhost:3306/skillmatch`
- `DB_POOL_SIZE` - Connection pool size (default: 10)
- `DB_POOL_TIMEOUT` - Connection timeout in seconds (default: 30)
- `DB_POOL_RECYCLE` - Connection recycle time in seconds (default: 3600)

### File Upload Settings
- `UPLOAD_FOLDER` - Directory for uploaded files (default: `uploads`)
- `MAX_CONTENT_LENGTH` - Maximum request size in bytes (default: 16MB)
- `MAX_FILE_SIZE` - Maximum file size in bytes (default: 16MB)

### Export Settings
- `EXPORT_FOLDER` - Directory for generated reports (default: `exports`)
- `EXPORT_RETENTION_DAYS` - Days to keep exported files (default: 7)

### NLP Model Settings
- `SPACY_MODEL` - spaCy model name (default: `en_core_web_sm`)
  - Development: `en_core_web_sm` (smaller, faster)
  - Production: `en_core_web_lg` (larger, more accurate)
- `SENTENCE_TRANSFORMER_MODEL` - Sentence transformer model (default: `all-MiniLM-L6-v2`)
- `NLP_BATCH_SIZE` - Batch size for NLP processing (default: 32)

### Cache Settings
- `CACHE_TYPE` - Cache backend (`simple`, `redis`)
- `CACHE_DEFAULT_TIMEOUT` - Cache timeout in seconds (default: 300)
- `REDIS_URL` - Redis connection URL (required if `CACHE_TYPE=redis`)

### Matching Engine Settings
- `STRONG_MATCH_THRESHOLD` - Threshold for "Strong Match" (default: 80)
- `GOOD_MATCH_THRESHOLD` - Threshold for "Good Match" (default: 60)
- `MODERATE_MATCH_THRESHOLD` - Threshold for "Moderate Match" (default: 40)
- `MATCHING_TIMEOUT` - Maximum matching time in seconds (default: 60)
- `MAX_BATCH_SIZE` - Maximum resumes per batch (default: 50)

### Processing Settings
- `ENABLE_PARALLEL_PROCESSING` - Enable parallel processing (`true`/`false`)
- `MAX_WORKERS` - Number of worker processes (default: 4)

### API Settings
- `API_RATE_LIMIT` - Rate limit per user (default: `100 per hour`)
- `CORS_ORIGINS` - Allowed CORS origins (comma-separated)

### Logging Settings
- `LOG_LEVEL` - Logging level (`DEBUG`, `INFO`, `WARNING`, `ERROR`)
- `LOG_FILE` - Log file path (optional, logs to console if not set)

## Configuration Validation

The configuration system includes automatic validation:

```python
from config import get_config

# Get and validate configuration
config = get_config('production')  # Raises ConfigurationError if invalid
```

### Validation Rules

1. **Required directories** must exist or be creatable
2. **Match thresholds** must be in ascending order (0 < moderate < good < strong ≤ 100)
3. **File sizes** must be positive
4. **Batch sizes** must be positive
5. **Timeouts** must be positive
6. **Worker counts** must be positive

### Production-Specific Validation

Additional checks for production:
- `SECRET_KEY` must not be the default value
- `DEBUG` must be `False`
- SQLite usage triggers a warning (PostgreSQL recommended)

## Usage in Code

### Basic Usage

```python
from config import get_config

# Get configuration for current environment
config = get_config()

# Access configuration values
database_url = config.SQLALCHEMY_DATABASE_URI
upload_folder = config.UPLOAD_FOLDER
max_batch_size = config.MAX_BATCH_SIZE
```

### Initialize Flask App

```python
from flask import Flask
from config import get_config

app = Flask(__name__)
config = get_config()
app.config.from_object(config)

# Initialize app-specific settings
config.init_app(app)
```

### Environment-Specific Configuration

```python
from config import get_config

# Explicitly specify environment
dev_config = get_config('development')
prod_config = get_config('production')
test_config = get_config('testing')
```

## Security Best Practices

1. **Never commit `.env` files** - They contain sensitive information
2. **Use strong SECRET_KEY** - Generate with: `python -c "import secrets; print(secrets.token_hex(32))"`
3. **Use PostgreSQL in production** - SQLite is not recommended for production
4. **Enable Redis caching** - Improves performance significantly
5. **Set appropriate CORS_ORIGINS** - Don't use `*` in production
6. **Use HTTPS** - Always use secure connections in production
7. **Rotate secrets regularly** - Update SECRET_KEY periodically
8. **Limit file sizes** - Prevent DoS attacks via large uploads
9. **Enable rate limiting** - Protect against API abuse
10. **Review logs regularly** - Monitor for security issues

## Troubleshooting

### Configuration Validation Errors

If you see configuration validation errors:

```
ConfigurationError: Configuration validation failed:
  - SECRET_KEY must be changed in production
  - Invalid match thresholds: MODERATE(40) < GOOD(60) < STRONG(80)
```

Fix the issues in your `.env` file and restart the application.

### Database Connection Issues

If database connection fails:
1. Verify `DATABASE_URL` is correct
2. Check database server is running
3. Verify credentials are correct
4. Check network connectivity

### File Upload Issues

If file uploads fail:
1. Verify `UPLOAD_FOLDER` exists and is writable
2. Check `MAX_FILE_SIZE` is appropriate
3. Verify disk space is available

### NLP Model Issues

If NLP models fail to load:
1. Install required models: `python -m spacy download en_core_web_sm`
2. Verify `SPACY_MODEL` name is correct
3. Check internet connectivity for model downloads

## Environment Variables Reference

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| FLASK_ENV | string | development | Environment mode |
| SECRET_KEY | string | dev-secret-key | Secret key for sessions |
| DATABASE_URL | string | sqlite:///skillmatch.db | Database connection |
| UPLOAD_FOLDER | path | uploads | Upload directory |
| MAX_FILE_SIZE | int | 16777216 | Max file size (bytes) |
| SPACY_MODEL | string | en_core_web_sm | spaCy model name |
| CACHE_TYPE | string | simple | Cache backend |
| REDIS_URL | string | None | Redis connection URL |
| STRONG_MATCH_THRESHOLD | int | 80 | Strong match threshold |
| GOOD_MATCH_THRESHOLD | int | 60 | Good match threshold |
| MODERATE_MATCH_THRESHOLD | int | 40 | Moderate match threshold |
| MAX_BATCH_SIZE | int | 50 | Max resumes per batch |
| ENABLE_PARALLEL_PROCESSING | bool | true | Enable parallel processing |
| MAX_WORKERS | int | 4 | Number of workers |
| LOG_LEVEL | string | INFO | Logging level |

For a complete list, see `.env.example` and `.env.production.example`.
