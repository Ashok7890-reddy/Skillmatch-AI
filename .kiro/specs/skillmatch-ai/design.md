# Design Document

## Overview

SkillMatch AI is built as a full-stack web application with a Python-based backend for NLP/ML processing and a modern JavaScript frontend for the interactive dashboard. The system follows a microservices-inspired architecture with clear separation between document processing, matching engine, analytics, and presentation layers.

### Technology Stack

**Backend:**
- Python 3.9+ for ML/NLP processing
- Flask or FastAPI for REST API
- spaCy for NLP and named entity recognition
- scikit-learn for ML algorithms and feature extraction
- NLTK for text preprocessing
- Sentence-transformers (BERT) for semantic embeddings
- pandas for data manipulation
- SQLite or PostgreSQL for data persistence

**Frontend:**
- React.js for UI components
- D3.js or Chart.js for data visualizations
- Tailwind CSS or Material-UI for styling
- Axios for API communication
- React Router for navigation

**Infrastructure:**
- Docker for containerization
- Redis for caching (optional)
- File storage for document uploads

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend Layer                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Upload UI  │  │  Results UI  │  │ Dashboard UI │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                            │
                    REST API (JSON)
                            │
┌─────────────────────────────────────────────────────────────┐
│                      API Gateway Layer                       │
│                    (Flask/FastAPI Routes)                    │
└─────────────────────────────────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
┌───────▼────────┐  ┌──────▼──────┐  ┌────────▼────────┐
│   Document     │  │   Matching  │  │   Analytics     │
│   Processing   │  │   Engine    │  │   Service       │
│   Service      │  │   Service   │  │                 │
└───────┬────────┘  └──────┬──────┘  └────────┬────────┘
        │                   │                   │
        └───────────────────┼───────────────────┘
                            │
                ┌───────────▼───────────┐
                │   Data Access Layer   │
                │   (Repository Pattern) │
                └───────────┬───────────┘
                            │
                ┌───────────▼───────────┐
                │   Database Layer      │
                │   (SQLite/PostgreSQL) │
                └───────────────────────┘
```

### Component Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant API
    participant DocProcessor
    participant MatchEngine
    participant Database
    
    User->>Frontend: Upload Resume + Job Description
    Frontend->>API: POST /api/match
    API->>DocProcessor: Extract text from documents
    DocProcessor->>DocProcessor: Preprocess text (tokenize, lemmatize)
    DocProcessor->>MatchEngine: Send processed text
    MatchEngine->>MatchEngine: Extract skills (NER)
    MatchEngine->>MatchEngine: Generate embeddings
    MatchEngine->>MatchEngine: Calculate similarity score
    MatchEngine->>Database: Store results
    Database-->>MatchEngine: Confirm storage
    MatchEngine-->>API: Return match results
    API-->>Frontend: JSON response with scores
    Frontend-->>User: Display ranked candidates
```

## Components and Interfaces

### 1. Document Processing Service

**Responsibilities:**
- Accept uploaded files (PDF, TXT, DOCX)
- Extract raw text from documents
- Perform text preprocessing (cleaning, normalization)
- Handle file validation and error cases

**Key Classes:**

```python
class DocumentProcessor:
    def extract_text(self, file_path: str, file_type: str) -> str
    def preprocess_text(self, text: str) -> str
    def validate_document(self, file_path: str) -> bool

class TextPreprocessor:
    def tokenize(self, text: str) -> List[str]
    def remove_stopwords(self, tokens: List[str]) -> List[str]
    def lemmatize(self, tokens: List[str]) -> List[str]
    def clean_text(self, text: str) -> str
```

**API Endpoints:**
- `POST /api/documents/upload` - Upload document
- `GET /api/documents/{id}` - Retrieve document metadata
- `DELETE /api/documents/{id}` - Delete document

### 2. Matching Engine Service

**Responsibilities:**
- Extract skills and entities from text
- Generate feature vectors and embeddings
- Calculate semantic similarity scores
- Identify matched and missing skills
- Rank candidates by match score

**Key Classes:**

```python
class SkillExtractor:
    def __init__(self, nlp_model):
        self.nlp = nlp_model
    
    def extract_skills(self, text: str) -> List[Skill]
    def categorize_skills(self, skills: List[Skill]) -> Dict[str, List[Skill]]
    def normalize_skill_names(self, skills: List[Skill]) -> List[Skill]

class EmbeddingGenerator:
    def __init__(self, model_name: str = "bert-base-uncased"):
        self.model = SentenceTransformer(model_name)
    
    def generate_embedding(self, text: str) -> np.ndarray
    def generate_tfidf_features(self, texts: List[str]) -> np.ndarray

class SimilarityCalculator:
    def cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float
    def calculate_match_score(self, resume_embedding, job_embedding) -> float
    def compute_skill_relevance(self, skill: str, job_desc: str) -> float

class MatchingEngine:
    def __init__(self):
        self.skill_extractor = SkillExtractor()
        self.embedding_generator = EmbeddingGenerator()
        self.similarity_calculator = SimilarityCalculator()
    
    def match_resume_to_job(self, resume: Resume, job: JobDescription) -> MatchResult
    def rank_candidates(self, resumes: List[Resume], job: JobDescription) -> List[MatchResult]
    def identify_skill_gaps(self, resume_skills: List[Skill], job_skills: List[Skill]) -> List[Skill]
```

**API Endpoints:**
- `POST /api/match/single` - Match one resume to job
- `POST /api/match/batch` - Match multiple resumes to job
- `GET /api/match/results/{job_id}` - Get all match results for a job
- `GET /api/match/details/{match_id}` - Get detailed match analysis

### 3. Analytics Service

**Responsibilities:**
- Aggregate data across matches
- Calculate skill frequency and trends
- Generate visualization data
- Support filtering and date range queries

**Key Classes:**

```python
class AnalyticsEngine:
    def get_top_skills(self, limit: int = 10, date_range: DateRange = None) -> List[SkillFrequency]
    def get_skill_trends(self, date_range: DateRange) -> Dict[str, List[TrendPoint]]
    def get_candidate_statistics(self, job_id: str = None) -> CandidateStats
    def get_match_score_distribution(self) -> Dict[str, int]

class SkillFrequency:
    skill_name: str
    count: int
    percentage: float

class TrendPoint:
    date: datetime
    count: int
    skill_name: str
```

**API Endpoints:**
- `GET /api/analytics/skills/top` - Top skills across all candidates
- `GET /api/analytics/skills/trends` - Skill demand trends
- `GET /api/analytics/candidates/stats` - Candidate pool statistics
- `GET /api/analytics/matches/distribution` - Match score distribution

### 4. Job Management Service

**Responsibilities:**
- Store and retrieve job descriptions
- Manage job posting lifecycle
- Version control for job updates

**Key Classes:**

```python
class JobRepository:
    def create_job(self, job: JobDescription) -> str
    def get_job(self, job_id: str) -> JobDescription
    def update_job(self, job_id: str, job: JobDescription) -> JobDescription
    def delete_job(self, job_id: str) -> bool
    def list_jobs(self, filters: Dict = None) -> List[JobDescription]

class JobDescription:
    id: str
    title: str
    description: str
    required_skills: List[Skill]
    created_at: datetime
    updated_at: datetime
    version: int
```

**API Endpoints:**
- `POST /api/jobs` - Create new job
- `GET /api/jobs` - List all jobs
- `GET /api/jobs/{id}` - Get job details
- `PUT /api/jobs/{id}` - Update job
- `DELETE /api/jobs/{id}` - Delete job

### 5. Export Service

**Responsibilities:**
- Generate PDF and CSV reports
- Format data for export
- Handle report templates

**Key Classes:**

```python
class ReportGenerator:
    def generate_pdf_report(self, match_results: List[MatchResult], job: JobDescription) -> bytes
    def generate_csv_report(self, match_results: List[MatchResult]) -> str
    def generate_analytics_report(self, analytics_data: Dict) -> bytes

class ReportFormatter:
    def format_match_results(self, results: List[MatchResult]) -> Dict
    def format_analytics_data(self, data: Dict) -> Dict
```

**API Endpoints:**
- `POST /api/export/matches/pdf` - Export matches as PDF
- `POST /api/export/matches/csv` - Export matches as CSV
- `POST /api/export/analytics/pdf` - Export analytics as PDF

## Data Models

### Core Entities

```python
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional
from enum import Enum

class SkillCategory(Enum):
    TECHNICAL = "technical"
    SOFT_SKILL = "soft_skill"
    CERTIFICATION = "certification"
    LANGUAGE = "language"
    TOOL = "tool"

@dataclass
class Skill:
    name: str
    category: SkillCategory
    relevance_score: float = 0.0
    normalized_name: str = ""
    
    def __post_init__(self):
        if not self.normalized_name:
            self.normalized_name = self.name.lower().strip()

@dataclass
class Resume:
    id: str
    candidate_name: str
    file_path: str
    raw_text: str
    processed_text: str
    extracted_skills: List[Skill]
    embedding: Optional[np.ndarray] = None
    uploaded_at: datetime = None
    
@dataclass
class JobDescription:
    id: str
    title: str
    company: str
    description: str
    raw_text: str
    processed_text: str
    required_skills: List[Skill]
    embedding: Optional[np.ndarray] = None
    created_at: datetime = None
    version: int = 1

@dataclass
class MatchResult:
    id: str
    resume_id: str
    job_id: str
    match_score: float  # 0-100
    matched_skills: List[Skill]
    missing_skills: List[Skill]
    skill_overlap_percentage: float
    qualification_level: str  # "Strong Match", "Good Match", etc.
    created_at: datetime = None
    
    def get_qualification_level(self) -> str:
        if self.match_score >= 80:
            return "Strong Match"
        elif self.match_score >= 60:
            return "Good Match"
        elif self.match_score >= 40:
            return "Moderate Match"
        else:
            return "Weak Match"

@dataclass
class CandidateProfile:
    resume: Resume
    match_results: List[MatchResult]
    average_match_score: float
    top_skills: List[Skill]
```

### Database Schema

```sql
-- Resumes table
CREATE TABLE resumes (
    id VARCHAR(36) PRIMARY KEY,
    candidate_name VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    raw_text TEXT,
    processed_text TEXT,
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_candidate_name (candidate_name),
    INDEX idx_uploaded_at (uploaded_at)
);

-- Job descriptions table
CREATE TABLE job_descriptions (
    id VARCHAR(36) PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    company VARCHAR(255),
    description TEXT NOT NULL,
    raw_text TEXT,
    processed_text TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    version INT DEFAULT 1,
    INDEX idx_title (title),
    INDEX idx_created_at (created_at)
);

-- Skills table
CREATE TABLE skills (
    id VARCHAR(36) PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE,
    normalized_name VARCHAR(255) NOT NULL,
    category VARCHAR(50) NOT NULL,
    INDEX idx_normalized_name (normalized_name),
    INDEX idx_category (category)
);

-- Resume skills junction table
CREATE TABLE resume_skills (
    resume_id VARCHAR(36) NOT NULL,
    skill_id VARCHAR(36) NOT NULL,
    relevance_score FLOAT DEFAULT 0.0,
    PRIMARY KEY (resume_id, skill_id),
    FOREIGN KEY (resume_id) REFERENCES resumes(id) ON DELETE CASCADE,
    FOREIGN KEY (skill_id) REFERENCES skills(id) ON DELETE CASCADE
);

-- Job skills junction table
CREATE TABLE job_skills (
    job_id VARCHAR(36) NOT NULL,
    skill_id VARCHAR(36) NOT NULL,
    importance_score FLOAT DEFAULT 1.0,
    PRIMARY KEY (job_id, skill_id),
    FOREIGN KEY (job_id) REFERENCES job_descriptions(id) ON DELETE CASCADE,
    FOREIGN KEY (skill_id) REFERENCES skills(id) ON DELETE CASCADE
);

-- Match results table
CREATE TABLE match_results (
    id VARCHAR(36) PRIMARY KEY,
    resume_id VARCHAR(36) NOT NULL,
    job_id VARCHAR(36) NOT NULL,
    match_score FLOAT NOT NULL,
    skill_overlap_percentage FLOAT,
    qualification_level VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (resume_id) REFERENCES resumes(id) ON DELETE CASCADE,
    FOREIGN KEY (job_id) REFERENCES job_descriptions(id) ON DELETE CASCADE,
    INDEX idx_match_score (match_score),
    INDEX idx_job_id (job_id),
    INDEX idx_created_at (created_at)
);

-- Matched skills junction table
CREATE TABLE matched_skills (
    match_id VARCHAR(36) NOT NULL,
    skill_id VARCHAR(36) NOT NULL,
    is_matched BOOLEAN DEFAULT TRUE,
    PRIMARY KEY (match_id, skill_id),
    FOREIGN KEY (match_id) REFERENCES match_results(id) ON DELETE CASCADE,
    FOREIGN KEY (skill_id) REFERENCES skills(id) ON DELETE CASCADE
);
```

## Error Handling

### Error Categories

1. **Validation Errors (400)**
   - Invalid file format
   - Missing required fields
   - File size exceeds limit

2. **Processing Errors (422)**
   - Text extraction failure
   - NLP model errors
   - Embedding generation failure

3. **Not Found Errors (404)**
   - Document not found
   - Job not found
   - Match result not found

4. **Server Errors (500)**
   - Database connection failure
   - Model loading failure
   - Unexpected exceptions

### Error Response Format

```json
{
  "error": {
    "code": "INVALID_FILE_FORMAT",
    "message": "Unsupported file format. Please upload PDF, TXT, or DOCX files.",
    "details": {
      "uploaded_format": ".xlsx",
      "supported_formats": [".pdf", ".txt", ".docx"]
    },
    "timestamp": "2025-11-14T10:30:00Z"
  }
}
```

### Error Handling Strategy

```python
class SkillMatchException(Exception):
    def __init__(self, message: str, code: str, details: Dict = None):
        self.message = message
        self.code = code
        self.details = details or {}
        super().__init__(self.message)

class DocumentProcessingError(SkillMatchException):
    pass

class MatchingEngineError(SkillMatchException):
    pass

class ValidationError(SkillMatchException):
    pass

# Error handler decorator
def handle_errors(func):
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValidationError as e:
            return jsonify({"error": e.__dict__}), 400
        except DocumentProcessingError as e:
            return jsonify({"error": e.__dict__}), 422
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}", exc_info=True)
            return jsonify({
                "error": {
                    "code": "INTERNAL_ERROR",
                    "message": "An unexpected error occurred. Please try again.",
                    "timestamp": datetime.utcnow().isoformat()
                }
            }), 500
    return wrapper
```

## Testing Strategy

### Unit Testing

**Backend Tests:**
- Test each service class independently
- Mock external dependencies (database, file system)
- Test NLP pipeline components (tokenization, skill extraction)
- Test similarity calculation algorithms
- Test data validation logic

**Frontend Tests:**
- Test React components with Jest and React Testing Library
- Test state management logic
- Test API integration with mocked responses
- Test form validation

**Test Coverage Target:** 80% code coverage

### Integration Testing

- Test API endpoints end-to-end
- Test document upload and processing flow
- Test matching engine with real documents
- Test database operations
- Test error handling across layers

### Performance Testing

- Load testing with 100+ concurrent users
- Test processing time for 50 resumes
- Test dashboard rendering with large datasets
- Test database query performance

### Test Data

- Create sample resumes (10-20) covering various skill sets
- Create sample job descriptions (5-10) for different roles
- Include edge cases: empty resumes, malformed PDFs, special characters

### Testing Tools

- pytest for Python backend tests
- Jest for JavaScript frontend tests
- Postman/Newman for API testing
- Locust or JMeter for load testing
- Coverage.py for code coverage

## Performance Considerations

### Optimization Strategies

1. **Caching:**
   - Cache processed embeddings for frequently accessed documents
   - Cache skill extraction results
   - Use Redis for session and result caching

2. **Batch Processing:**
   - Process multiple resumes in parallel using multiprocessing
   - Batch database inserts for skills and match results

3. **Lazy Loading:**
   - Load dashboard visualizations on demand
   - Paginate large result sets

4. **Model Optimization:**
   - Use quantized or distilled BERT models for faster inference
   - Pre-compute TF-IDF vectors for job descriptions

5. **Database Indexing:**
   - Index frequently queried columns (match_score, created_at)
   - Use database connection pooling

### Scalability Considerations

- Containerize services with Docker for horizontal scaling
- Use message queues (RabbitMQ/Celery) for async processing
- Implement rate limiting on API endpoints
- Consider cloud storage (S3) for document storage at scale

## Security Considerations

1. **File Upload Security:**
   - Validate file types and sizes
   - Scan uploaded files for malware
   - Store files outside web root

2. **Data Privacy:**
   - Encrypt sensitive candidate data
   - Implement access controls
   - Comply with GDPR/data protection regulations

3. **API Security:**
   - Implement authentication (JWT tokens)
   - Use HTTPS for all communications
   - Implement rate limiting
   - Validate and sanitize all inputs

4. **Database Security:**
   - Use parameterized queries to prevent SQL injection
   - Encrypt database connections
   - Regular security audits

## Deployment Architecture

```
┌─────────────────────────────────────────┐
│         Load Balancer (Nginx)           │
└─────────────────┬───────────────────────┘
                  │
        ┌─────────┴─────────┐
        │                   │
┌───────▼────────┐  ┌──────▼────────┐
│  Frontend      │  │  Backend API  │
│  Container     │  │  Container    │
│  (React)       │  │  (Flask)      │
└────────────────┘  └───────┬───────┘
                            │
                    ┌───────┴────────┐
                    │                │
            ┌───────▼──────┐  ┌─────▼──────┐
            │  PostgreSQL  │  │   Redis    │
            │  Database    │  │   Cache    │
            └──────────────┘  └────────────┘
```

### Deployment Steps

1. Build Docker images for frontend and backend
2. Set up database and run migrations
3. Configure environment variables
4. Deploy containers to cloud platform (AWS, GCP, Azure)
5. Set up monitoring and logging
6. Configure CI/CD pipeline for automated deployments

## Future Enhancements

1. **Advanced Features:**
   - Multi-language support for international resumes
   - Video resume analysis
   - Interview scheduling integration
   - Candidate ranking with custom weights

2. **ML Improvements:**
   - Fine-tune BERT models on recruitment data
   - Implement active learning for continuous improvement
   - Add explainable AI features

3. **Integration:**
   - ATS (Applicant Tracking System) integration
   - LinkedIn profile import
   - Email notification system
   - Calendar integration

4. **Analytics:**
   - Predictive analytics for hiring success
   - Diversity and inclusion metrics
   - Time-to-hire analytics
