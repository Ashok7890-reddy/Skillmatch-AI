# SkillMatch AI

An intelligent recruitment platform that leverages natural language processing (NLP) and machine learning (ML) to match candidates with job opportunities. The system analyzes resumes and job descriptions to compute semantic similarity scores, extract key skills, and provide actionable insights through an interactive visual analytics dashboard.

## Features

- **Smart Resume Matching**: Upload resumes and job descriptions to get AI-powered match scores
- **Skill Extraction**: Automatically extract and categorize technical skills, soft skills, and certifications
- **Skill Gap Analysis**: Identify missing skills and get recommendations for improvement
- **Analytics Dashboard**: Visualize hiring trends, top skills, and candidate statistics
- **Batch Processing**: Process multiple resumes simultaneously for efficient candidate screening
- **Export Reports**: Generate PDF and CSV reports for sharing with stakeholders
- **Job Management**: Save and manage multiple job descriptions for reuse

## Table of Contents

- [Prerequisites](#prerequisites)
- [Quick Start with Docker](#quick-start-with-docker-recommended)
- [Manual Setup](#manual-setup-development)
- [Configuration](#configuration)
- [Usage](#usage)
- [API Documentation](#api-documentation)
- [Project Structure](#project-structure)
- [Technologies](#technologies)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)

## Prerequisites

### For Docker Setup (Recommended)
- [Docker Desktop](https://www.docker.com/products/docker-desktop) (version 20.10 or higher)
- Docker Compose (included with Docker Desktop)
- 4GB RAM minimum, 8GB recommended
- 10GB free disk space

### For Manual Setup
- **Python 3.9 or higher**
  - Windows: Download from [python.org](https://www.python.org/downloads/)
  - macOS: `brew install python@3.9`
  - Linux: `sudo apt-get install python3.9 python3.9-venv`
- **Node.js 16.x or higher** and npm
  - Download from [nodejs.org](https://nodejs.org/)
  - Or use nvm: `nvm install 16`
- **Git** for version control
- **PostgreSQL 12 or higher** (optional, SQLite used by default)

## Quick Start with Docker (Recommended)

The easiest way to run SkillMatch AI is using Docker. This method handles all dependencies and configuration automatically.

### 1. Clone the Repository

```bash
git clone <repository-url>
cd skillmatch-ai
```

### 2. Configure Environment Variables

```bash
# Copy the example environment file
cp .env.docker.example .env

# Edit .env and update the following (IMPORTANT for security):
# - POSTGRES_PASSWORD: Set a strong database password
# - SECRET_KEY: Generate a random secret key
```

**Generate a secure secret key:**
```bash
# Python method
python -c "import secrets; print(secrets.token_hex(32))"

# OpenSSL method
openssl rand -hex 32
```

### 3. Start the Application

```bash
# Using Docker Compose
docker-compose up -d

# Or using Makefile (if available)
make up
```

This will:
- Build the backend and frontend Docker images
- Start PostgreSQL database
- Initialize the database schema
- Download required NLP models
- Start all services

### 4. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:5000
- **API Health Check**: http://localhost:5000/health
- **API Documentation**: http://localhost:5000/api/docs

### 5. Useful Docker Commands

```bash
# View logs from all services
docker-compose logs -f

# View logs from specific service
docker-compose logs -f backend
docker-compose logs -f frontend

# Stop the application
docker-compose down

# Stop and remove all data (including database)
docker-compose down -v

# Restart services
docker-compose restart

# Rebuild images after code changes
docker-compose build
docker-compose up -d

# Check service status
docker-compose ps

# Access backend shell
docker-compose exec backend sh

# Access database shell
docker-compose exec database psql -U skillmatch_user -d skillmatch
```

### 6. Using Makefile Commands

If you have `make` installed, you can use these convenient commands:

```bash
make help          # Show all available commands
make up            # Start all services
make down          # Stop all services
make logs          # View all logs
make logs-backend  # View backend logs
make restart       # Restart all services
make clean         # Remove all containers and volumes
make backup        # Backup database
make health        # Check service health
```

## Manual Setup (Development)

For development or if you prefer not to use Docker, follow these steps to run the application locally.

### Backend Setup

#### 1. Navigate to Backend Directory

```bash
cd backend
```

#### 2. Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

#### 3. Install Python Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

#### 4. Download NLP Models

```bash
# Download spaCy English language model
python -m spacy download en_core_web_sm

# Download NLTK data (punkt tokenizer, stopwords)
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"
```

#### 5. Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env and configure:
# - DATABASE_URL (default: sqlite:///skillmatch.db)
# - SECRET_KEY (generate a random key)
# - UPLOAD_FOLDER, CACHE_FOLDER, EXPORT_FOLDER paths
```

#### 6. Initialize Database

```bash
# The database will be automatically initialized on first run
# Or manually initialize:
python -c "from models import init_db; init_db()"
```

#### 7. Start Backend Server

```bash
# Development mode (with auto-reload)
python app.py

# Or with Flask CLI
export FLASK_APP=app.py
export FLASK_ENV=development
flask run
```

The backend will be available at **http://localhost:5000**

### Frontend Setup

#### 1. Navigate to Frontend Directory

```bash
cd frontend
```

#### 2. Install Node Dependencies

```bash
npm install
```

#### 3. Configure Environment

```bash
# Copy example environment file
cp .env.example .env.development

# Edit .env.development and set:
# VITE_API_BASE_URL=http://localhost:5000
```

#### 4. Start Development Server

```bash
npm run dev
```

The frontend will be available at **http://localhost:3000**

#### 5. Build for Production

```bash
# Build production bundle
npm run build

# Preview production build
npm run preview
```

## Configuration

### Backend Environment Variables

Create a `.env` file in the `backend/` directory:

```bash
# Flask Configuration
FLASK_APP=app.py
FLASK_ENV=development  # or production
SECRET_KEY=your-secret-key-here

# Database Configuration
DATABASE_URL=sqlite:///skillmatch.db
# For PostgreSQL: postgresql://user:password@localhost:5432/skillmatch

# File Upload Settings
MAX_CONTENT_LENGTH=16777216  # 16MB in bytes
UPLOAD_FOLDER=uploads
CACHE_FOLDER=cache
EXPORT_FOLDER=exports

# NLP Model Settings
SPACY_MODEL=en_core_web_sm
SENTENCE_TRANSFORMER_MODEL=all-MiniLM-L6-v2

# CORS Settings (for development)
CORS_ORIGINS=http://localhost:3000
```

### Frontend Environment Variables

Create a `.env.development` file in the `frontend/` directory:

```bash
# API Configuration
VITE_API_BASE_URL=http://localhost:5000

# Application Settings
VITE_APP_NAME=SkillMatch AI
VITE_MAX_FILE_SIZE=16777216  # 16MB
```

For production, create `.env.production`:

```bash
VITE_API_BASE_URL=https://your-production-api.com
VITE_APP_NAME=SkillMatch AI
```

## Usage

### 1. Upload Resumes and Job Descriptions

1. Navigate to the **Upload** page
2. Upload one or more resumes (PDF, TXT, or DOCX format)
3. Enter or paste a job description
4. Click **Match Candidates** to start the analysis

### 2. View Match Results

- See ranked list of candidates with match scores (0-100)
- Click on a candidate to view detailed analysis
- View matched skills, missing skills, and skill categories
- See qualification level (Strong Match, Good Match, etc.)

### 3. Explore Analytics Dashboard

- View top skills across all candidates
- Analyze skill trends over time
- See candidate pool statistics
- Explore match score distribution
- Interactive charts and visualizations

### 4. Manage Job Descriptions

- Save job descriptions for reuse
- Edit and update existing jobs
- View match history for each job
- Delete outdated job postings

### 5. Export Reports

- Export match results as PDF or CSV
- Generate analytics reports with charts
- Share insights with stakeholders

## API Documentation

The API documentation is available at:
- **Swagger UI**: http://localhost:5000/api/docs (when running)
- **OpenAPI Spec**: See [API_DOCUMENTATION.md](API_DOCUMENTATION.md)

### Quick API Examples

**Upload and Match Resume:**
```bash
curl -X POST http://localhost:5000/api/match/single \
  -F "resume=@resume.pdf" \
  -F "job_description=Software Engineer with Python and React experience"
```

**Get Match Results:**
```bash
curl http://localhost:5000/api/match/results/{job_id}
```

**Get Top Skills:**
```bash
curl http://localhost:5000/api/analytics/skills/top?limit=10
```

For complete API documentation, see [API_DOCUMENTATION.md](API_DOCUMENTATION.md)

## Project Structure

```
skillmatch-ai/
├── backend/                    # Python backend
│   ├── api/                   # REST API endpoints
│   │   ├── documents.py       # Document upload endpoints
│   │   ├── matching.py        # Matching endpoints
│   │   ├── jobs.py            # Job management endpoints
│   │   ├── analytics.py       # Analytics endpoints
│   │   └── export.py          # Export endpoints
│   ├── models/                # Database models
│   │   ├── resume.py          # Resume model
│   │   ├── job.py             # Job description model
│   │   ├── skill.py           # Skill model
│   │   └── match_result.py    # Match result model
│   ├── repositories/          # Data access layer
│   │   ├── resume_repository.py
│   │   ├── job_repository.py
│   │   ├── skill_repository.py
│   │   └── match_result_repository.py
│   ├── services/              # Business logic
│   │   ├── document_processor.py    # Text extraction & preprocessing
│   │   ├── skill_extractor.py       # NLP skill extraction
│   │   ├── embedding_generator.py   # Semantic embeddings
│   │   ├── matching_engine.py       # Core matching logic
│   │   ├── analytics_engine.py      # Analytics calculations
│   │   └── report_generator.py      # PDF/CSV generation
│   ├── utils/                 # Utility functions
│   ├── uploads/               # Uploaded files
│   ├── cache/                 # Cached embeddings
│   ├── exports/               # Generated reports
│   ├── app.py                 # Flask application entry point
│   ├── config.py              # Configuration
│   ├── requirements.txt       # Python dependencies
│   └── Dockerfile             # Backend Docker image
├── frontend/                  # React frontend
│   ├── src/
│   │   ├── components/        # Reusable React components
│   │   │   ├── upload/        # Upload components
│   │   │   ├── results/       # Results display components
│   │   │   ├── analytics/     # Analytics visualizations
│   │   │   ├── jobs/          # Job management components
│   │   │   └── common/        # Shared components
│   │   ├── pages/             # Page components
│   │   │   ├── UploadPage.jsx
│   │   │   ├── ResultsPage.jsx
│   │   │   ├── DashboardPage.jsx
│   │   │   └── JobsPage.jsx
│   │   ├── services/          # API services
│   │   │   └── api.js         # Axios API client
│   │   ├── utils/             # Utility functions
│   │   ├── App.jsx            # Main app component
│   │   └── main.jsx           # Entry point
│   ├── public/                # Static assets
│   ├── package.json           # Node dependencies
│   ├── vite.config.js         # Vite configuration
│   ├── tailwind.config.js     # Tailwind CSS config
│   └── Dockerfile             # Frontend Docker image
├── docker-compose.yml         # Docker Compose configuration
├── docker-compose.dev.yml     # Development Docker Compose
├── Makefile                   # Convenient Docker commands
├── .env.docker.example        # Example environment variables
├── README.md                  # This file
├── API_DOCUMENTATION.md       # API documentation
└── USER_GUIDE.md              # User guide for recruiters
```

## Technologies

### Backend
- **Flask 3.0** - Lightweight web framework
- **spaCy 3.7** - Industrial-strength NLP
- **scikit-learn 1.3** - Machine learning algorithms
- **sentence-transformers 2.2** - BERT-based semantic embeddings
- **NLTK 3.8** - Natural language toolkit
- **SQLAlchemy 2.0** - SQL toolkit and ORM
- **pandas 2.1** - Data manipulation and analysis
- **PyPDF2 / pdfplumber** - PDF text extraction
- **python-docx** - DOCX file processing
- **ReportLab** - PDF report generation

### Frontend
- **React 18** - UI library
- **Vite 5** - Fast build tool and dev server
- **React Router 6** - Client-side routing
- **Tailwind CSS 3** - Utility-first CSS framework
- **Chart.js 4** - Interactive charts
- **D3.js 7** - Advanced data visualizations
- **Axios** - HTTP client
- **React Toastify** - Toast notifications

### Infrastructure
- **Docker & Docker Compose** - Containerization
- **PostgreSQL 16** - Production database
- **SQLite** - Development database
- **Nginx** - Frontend web server (production)

## Troubleshooting

### Common Issues

#### Docker Issues

**Problem**: `docker-compose` command not found
```bash
# Solution: Use docker compose (without hyphen) for newer Docker versions
docker compose up -d
```

**Problem**: Port already in use (3000 or 5000)
```bash
# Solution: Change ports in .env file
FRONTEND_PORT=3001
BACKEND_PORT=5001

# Or stop the conflicting service
# Windows: netstat -ano | findstr :5000
# Linux/Mac: lsof -ti:5000 | xargs kill
```

**Problem**: Backend container keeps restarting
```bash
# Check logs for errors
docker-compose logs backend

# Common causes:
# - Database not ready: Wait 30 seconds and check again
# - Missing environment variables: Check .env file
# - NLP model download failed: Rebuild image with docker-compose build --no-cache backend
```

#### Backend Issues

**Problem**: `ModuleNotFoundError: No module named 'spacy'`
```bash
# Solution: Ensure virtual environment is activated and dependencies installed
pip install -r requirements.txt
```

**Problem**: `OSError: [E050] Can't find model 'en_core_web_sm'`
```bash
# Solution: Download the spaCy model
python -m spacy download en_core_web_sm
```

**Problem**: Database connection errors
```bash
# For SQLite: Ensure the backend directory is writable
# For PostgreSQL: Check DATABASE_URL in .env
# Verify PostgreSQL is running: docker-compose ps database
```

**Problem**: File upload fails
```bash
# Solution: Check file size limits and folder permissions
# Ensure UPLOAD_FOLDER exists and is writable
mkdir -p uploads cache exports
chmod 755 uploads cache exports
```

#### Frontend Issues

**Problem**: `npm install` fails
```bash
# Solution: Clear npm cache and retry
npm cache clean --force
rm -rf node_modules package-lock.json
npm install
```

**Problem**: API requests fail with CORS errors
```bash
# Solution: Ensure backend CORS is configured correctly
# In backend config.py, add frontend URL to CORS_ORIGINS
CORS_ORIGINS=http://localhost:3000
```

**Problem**: Build fails with memory errors
```bash
# Solution: Increase Node.js memory limit
export NODE_OPTIONS="--max-old-space-size=4096"
npm run build
```

#### Performance Issues

**Problem**: Matching takes too long
```bash
# Solutions:
# - Reduce batch size (process fewer resumes at once)
# - Use smaller NLP model: en_core_web_sm instead of en_core_web_lg
# - Enable caching for embeddings
# - Increase Docker memory allocation (Docker Desktop settings)
```

**Problem**: High memory usage
```bash
# Solutions:
# - Use lighter sentence-transformer model: all-MiniLM-L6-v2
# - Clear cache folder periodically
# - Limit concurrent requests
```

### Getting Help

If you encounter issues not covered here:

1. Check the logs: `docker-compose logs -f` or `make logs`
2. Verify all prerequisites are installed with correct versions
3. Ensure all environment variables are set correctly
4. Try rebuilding Docker images: `docker-compose build --no-cache`
5. Check existing issues on GitHub
6. Create a new issue with:
   - Error message and full stack trace
   - Steps to reproduce
   - Environment details (OS, Docker version, etc.)

## Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes and commit: `git commit -am 'Add new feature'`
4. Push to the branch: `git push origin feature-name`
5. Submit a pull request

Please ensure:
- Code follows existing style conventions
- All tests pass
- New features include tests
- Documentation is updated

## License

MIT License - see LICENSE file for details

---

**SkillMatch AI** - Intelligent Recruitment Made Simple
