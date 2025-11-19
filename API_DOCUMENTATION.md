# SkillMatch AI - API Documentation

## Overview

The SkillMatch AI REST API provides endpoints for document management, resume-job matching, analytics, job management, and report generation. All endpoints return JSON responses and follow RESTful conventions.

**Base URL**: `http://localhost:5000` (development) or `https://your-domain.com` (production)

**API Version**: v1

**Content Type**: `application/json` (except file uploads which use `multipart/form-data`)

## Table of Contents

1. [Authentication](#authentication)
2. [Error Handling](#error-handling)
3. [Document Management](#document-management)
4. [Matching Operations](#matching-operations)
5. [Job Management](#job-management)
6. [Analytics](#analytics)
7. [Export & Reports](#export--reports)
8. [Rate Limiting](#rate-limiting)
9. [Examples](#examples)

## Authentication

**Current Version**: No authentication required (development mode)

**Future Versions**: Will support JWT token-based authentication

```http
Authorization: Bearer <your-jwt-token>
```

## Error Handling

All errors follow a consistent format:

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error message",
    "details": {
      "additional": "context"
    },
    "timestamp": "2025-11-18T10:30:00Z"
  }
}
```

### HTTP Status Codes

- `200 OK` - Request successful
- `201 Created` - Resource created successfully
- `400 Bad Request` - Invalid request parameters
- `404 Not Found` - Resource not found
- `408 Request Timeout` - Operation timed out
- `422 Unprocessable Entity` - Processing error
- `500 Internal Server Error` - Server error

### Common Error Codes

- `INVALID_REQUEST` - Malformed request
- `MISSING_PARAMETER` - Required parameter missing
- `INVALID_PARAMETER` - Invalid parameter value
- `NOT_FOUND` - Resource not found
- `INVALID_FILE_FORMAT` - Unsupported file type
- `PROCESSING_ERROR` - Document processing failed
- `MATCHING_ERROR` - Matching operation failed
- `DATABASE_ERROR` - Database operation failed
- `TIMEOUT` - Operation exceeded time limit
- `INTERNAL_ERROR` - Unexpected server error


## Document Management

### Upload Document

Upload a resume document for processing.

**Endpoint**: `POST /api/documents/upload`

**Content-Type**: `multipart/form-data`

**Parameters**:
- `file` (required): Document file (PDF, TXT, or DOCX)
- `candidate_name` (optional): Candidate name (extracted from filename if not provided)
- `process` (optional): Process document immediately (default: `true`)

**Request Example**:
```bash
curl -X POST http://localhost:5000/api/documents/upload \
  -F "file=@resume.pdf" \
  -F "candidate_name=John Doe" \
  -F "process=true"
```

**Response** (201 Created):
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "candidate_name": "John Doe",
  "file_path": "/app/uploads/20251118_103000_resume.pdf",
  "uploaded_at": "2025-11-18T10:30:00Z",
  "processed": true,
  "text_length": 2450,
  "processed_text_length": 1820,
  "message": "Document uploaded successfully"
}
```

**Error Responses**:
- `400` - No file provided or invalid format
- `422` - Processing failed
- `500` - Database or server error

---

### Get Document

Retrieve document information by ID.

**Endpoint**: `GET /api/documents/{document_id}`

**Query Parameters**:
- `include_text` (optional): Include full text content (default: `false`)

**Request Example**:
```bash
curl http://localhost:5000/api/documents/550e8400-e29b-41d4-a716-446655440000?include_text=false
```

**Response** (200 OK):
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "candidate_name": "John Doe",
  "file_path": "/app/uploads/20251118_103000_resume.pdf",
  "uploaded_at": "2025-11-18T10:30:00Z",
  "has_raw_text": true,
  "has_processed_text": true,
  "raw_text_length": 2450,
  "processed_text_length": 1820,
  "skills_count": 15,
  "skills": ["Python", "JavaScript", "React", "Machine Learning", "SQL"]
}
```

---

### List Documents

List all documents with pagination and search.

**Endpoint**: `GET /api/documents/`

**Query Parameters**:
- `page` (optional): Page number (default: `1`)
- `page_size` (optional): Items per page (default: `20`, max: `100`)
- `search` (optional): Search term for candidate name
- `order_by` (optional): Field to order by (default: `uploaded_at`)
- `order_desc` (optional): Order descending (default: `true`)

**Request Example**:
```bash
curl "http://localhost:5000/api/documents/?page=1&page_size=10&search=John"
```

**Response** (200 OK):
```json
{
  "documents": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "candidate_name": "John Doe",
      "uploaded_at": "2025-11-18T10:30:00Z",
      "has_processed_text": true
    }
  ],
  "pagination": {
    "page": 1,
    "page_size": 10,
    "total_count": 45,
    "total_pages": 5,
    "has_next": true,
    "has_prev": false
  }
}
```

---

### Delete Document

Delete a document by ID.

**Endpoint**: `DELETE /api/documents/{document_id}`

**Request Example**:
```bash
curl -X DELETE http://localhost:5000/api/documents/550e8400-e29b-41d4-a716-446655440000
```

**Response** (200 OK):
```json
{
  "message": "Document deleted successfully",
  "id": "550e8400-e29b-41d4-a716-446655440000"
}
```


## Matching Operations

### Match Single Resume

Match a single resume to a job description.

**Endpoint**: `POST /api/match/single`

**Content-Type**: `application/json`

**Request Body**:
```json
{
  "resume_id": "550e8400-e29b-41d4-a716-446655440000",
  "job_id": "660e8400-e29b-41d4-a716-446655440001",
  "save_result": true
}
```

**Alternative** (using raw text):
```json
{
  "resume_text": "Software Engineer with 5 years experience in Python...",
  "job_text": "Looking for a Senior Python Developer with ML experience...",
  "save_result": false
}
```

**Response** (200 OK):
```json
{
  "match_result": {
    "id": "770e8400-e29b-41d4-a716-446655440002",
    "resume_id": "550e8400-e29b-41d4-a716-446655440000",
    "job_id": "660e8400-e29b-41d4-a716-446655440001",
    "match_score": 85.5,
    "skill_overlap_percentage": 78.3,
    "qualification_level": "Strong Match",
    "matched_skills": [
      {"name": "Python", "relevance": 0.95},
      {"name": "Machine Learning", "relevance": 0.88},
      {"name": "SQL", "relevance": 0.82}
    ],
    "missing_skills": [
      {"name": "TensorFlow", "importance": 0.75},
      {"name": "Docker", "importance": 0.65}
    ],
    "created_at": "2025-11-18T10:35:00Z"
  },
  "summary": {
    "recommendation": "Strong candidate with excellent skill match",
    "strengths": ["Python", "Machine Learning", "Data Analysis"],
    "gaps": ["TensorFlow", "Docker"]
  }
}
```

**Error Responses**:
- `400` - Missing required parameters
- `404` - Resume or job not found
- `408` - Matching timeout (>60 seconds)
- `422` - Matching engine error

---

### Match Batch Resumes

Match multiple resumes to a single job description.

**Endpoint**: `POST /api/match/batch`

**Content-Type**: `application/json`

**Request Body**:
```json
{
  "resume_ids": [
    "550e8400-e29b-41d4-a716-446655440000",
    "550e8400-e29b-41d4-a716-446655440001",
    "550e8400-e29b-41d4-a716-446655440002"
  ],
  "job_id": "660e8400-e29b-41d4-a716-446655440001",
  "save_results": true,
  "use_parallel": true
}
```

**Response** (200 OK):
```json
{
  "match_results": [
    {
      "id": "770e8400-e29b-41d4-a716-446655440002",
      "resume_id": "550e8400-e29b-41d4-a716-446655440000",
      "match_score": 85.5,
      "qualification_level": "Strong Match"
    },
    {
      "id": "770e8400-e29b-41d4-a716-446655440003",
      "resume_id": "550e8400-e29b-41d4-a716-446655440001",
      "match_score": 72.3,
      "qualification_level": "Good Match"
    }
  ],
  "summary": {
    "total_candidates": 3,
    "strong_matches": 1,
    "good_matches": 1,
    "moderate_matches": 1,
    "weak_matches": 0,
    "average_score": 76.4
  }
}
```

**Constraints**:
- Maximum 50 resumes per batch
- 60-second timeout for entire batch

---

### Get Match Results

Get all match results for a specific job.

**Endpoint**: `GET /api/match/results/{job_id}`

**Query Parameters**:
- `limit` (optional): Maximum number of results
- `min_score` (optional): Minimum match score filter
- `max_score` (optional): Maximum match score filter

**Request Example**:
```bash
curl "http://localhost:5000/api/match/results/660e8400-e29b-41d4-a716-446655440001?min_score=70"
```

**Response** (200 OK):
```json
{
  "job_id": "660e8400-e29b-41d4-a716-446655440001",
  "matches": [
    {
      "id": "770e8400-e29b-41d4-a716-446655440002",
      "resume_id": "550e8400-e29b-41d4-a716-446655440000",
      "candidate_name": "John Doe",
      "match_score": 85.5,
      "skill_overlap_percentage": 78.3,
      "qualification_level": "Strong Match",
      "created_at": "2025-11-18T10:35:00Z"
    }
  ],
  "count": 1
}
```

---

### Get Match Details}
```


:35:00Z"8T10"2025-11-1at": created_},
  "on": 2
  "certificati  l": 3,
  t_skilsof   "2,
 hnical": 1
    "tecries": {skill_catego,
  "}
  ]    ": 0.75
"importance      l",
nicay": "tech  "categor",
    orFlowens"name": "T   {
    ": [
   kills_s
  "missing
  ],8
    } 0.8ance":elev    "rl",
  : "technicay"egor
      "cat",ingLearnhine ": "Mac"name{
      
    .95
    },ce": 0"relevan      cal",
": "technicategory
      "on", "Pyth":    "name  : [
    {
hed_skills" "matc
 tch",Ma: "Strong evel"ication_l
  "qualif": 78.3,ercentagel_overlap_p5,
  "skil: 85."_score
  "matchloper",vehon De"Senior Pyt: itle" "job_tDoe",
 : "John ame"ate_n"candid0001",
  46655444-a716-4b-41d0e8400-e2966"": id,
  "job_5440000"716-44665-e29b-41d4-a400e8550 "d":e_i
  "resum0002",44665544716-29b-41d4-a70e8400-ed": "7{
  "ison

```j OK):* (200Response*

**02
```4665544001d4-a716-49b-400-e2/770e84ch/details/matapi0/st:500://localhoh
curl http**:
```bast Example*Requesid}`

*/{match_ailstch/det`GET /api/mant**: 
**Endpoi.
resultch ific mat for a speclysismatch anaetailed Get d


## Matching Operations

### Match Single Resume

Match a single resume to a job description.

**Endpoint**: `POST /api/match/single`

**Content-Type**: `application/json`

**Request Body**:
```json
{
  "resume_id": "550e8400-e29b-41d4-a716-446655440000",
  "job_id": "660e8400-e29b-41d4-a716-446655440001",
  "save_result": true
}
```

**Response** (200 OK):
```json
{
  "match_result": {
    "id": "770e8400-e29b-41d4-a716-446655440002",
    "match_score": 85.5,
    "qualification_level": "Strong Match",
    "matched_skills": [{"name": "Python", "relevance": 0.95}],
    "missing_skills": [{"name": "TensorFlow", "importance": 0.75}]
  }
}
```

### Match Batch Resumes

**Endpoint**: `POST /api/match/batch`

**Request Body**:
```json
{
  "resume_ids": ["id1", "id2"],
  "job_id": "job-id",
  "save_results": true
}
```

### Get Match Results

**Endpoint**: `GET /api/match/results/{job_id}`

**Query Parameters**: `limit`, `min_score`, `max_score`

### Get Match Details

**Endpoint**: `GET /api/match/details/{match_id}`


## Job Management

### Create Job

Create a new job description.

**Endpoint**: `POST /api/jobs`

**Request Body**:
```json
{
  "title": "Senior Python Developer",
  "description": "Looking for experienced Python developer...",
  "company": "Tech Corp",
  "process": true
}
```

**Response** (201 Created):
```json
{
  "id": "660e8400-e29b-41d4-a716-446655440001",
  "title": "Senior Python Developer",
  "company": "Tech Corp",
  "created_at": "2025-11-18T10:30:00Z",
  "skills_count": 12,
  "message": "Job created successfully"
}
```

### List Jobs

**Endpoint**: `GET /api/jobs`

**Query Parameters**: `page`, `page_size`, `search`, `company`, `order_by`, `order_desc`

### Get Job

**Endpoint**: `GET /api/jobs/{job_id}`

**Query Parameters**: `include_skills` (default: `true`)

### Update Job

**Endpoint**: `PUT /api/jobs/{job_id}`

**Request Body**:
```json
{
  "title": "Updated Title",
  "description": "Updated description",
  "reprocess": true
}
```

### Delete Job

**Endpoint**: `DELETE /api/jobs/{job_id}`


## Analytics

### Get Top Skills

Get the most frequently occurring skills.

**Endpoint**: `GET /api/analytics/skills/top`

**Query Parameters**:
- `limit` (default: `10`, max: `100`)
- `source` (`resumes`, `jobs`, or `all`, default: `resumes`)
- `category` (optional): Filter by skill category
- `start_date` (optional): YYYY-MM-DD format
- `end_date` (optional): YYYY-MM-DD format

**Request Example**:
```bash
curl "http://localhost:5000/api/analytics/skills/top?limit=10&source=resumes"
```

**Response** (200 OK):
```json
{
  "skills": [
    {
      "name": "Python",
      "count": 45,
      "percentage": 75.0,
      "category": "technical"
    },
    {
      "name": "JavaScript",
      "count": 38,
      "percentage": 63.3,
      "category": "technical"
    }
  ],
  "count": 10,
  "filters": {
    "source": "resumes",
    "category": null
  }
}
```

### Get Skill Trends

Get skill demand trends over time.

**Endpoint**: `GET /api/analytics/skills/trends`

**Query Parameters**:
- `start_date` (default: 90 days ago)
- `end_date` (default: today)
- `interval` (`day`, `week`, `month`, default: `week`)
- `source` (`resumes`, `jobs`, default: `jobs`)
- `top_n` (default: `10`, max: `20`)

**Response** (200 OK):
```json
{
  "trends": {
    "Python": [
      {"date": "2025-10-01", "count": 12},
      {"date": "2025-10-08", "count": 15}
    ],
    "JavaScript": [
      {"date": "2025-10-01", "count": 10},
      {"date": "2025-10-08", "count": 13}
    ]
  }
}
```

### Get Candidate Statistics

Get candidate pool statistics.

**Endpoint**: `GET /api/analytics/candidates/stats`

**Query Parameters**: `job_id`, `start_date`, `end_date`

**Response** (200 OK):
```json
{
  "statistics": {
    "total_candidates": 60,
    "total_resumes": 60,
    "average_match_score": 68.5,
    "unique_skills": 145,
    "average_skills_per_resume": 12.3,
    "match_score_ranges": {
      "strong": 15,
      "good": 25,
      "moderate": 15,
      "weak": 5
    }
  }
}
```

### Get Match Score Distribution

Get match score distribution in buckets.

**Endpoint**: `GET /api/analytics/matches/distribution`

**Query Parameters**: `job_id`, `start_date`, `end_date`, `bucket_size` (default: `10`)

**Response** (200 OK):
```json
{
  "distribution": {
    "0-10": 2,
    "10-20": 3,
    "20-30": 5,
    "80-90": 12,
    "90-100": 8
  }
}
```


## Export & Reports

### Export Matches as PDF

Generate a PDF report of match results.

**Endpoint**: `POST /api/export/matches/pdf`

**Request Body**:
```json
{
  "job_id": "660e8400-e29b-41d4-a716-446655440001",
  "limit": 20,
  "min_score": 60,
  "include_job_info": true,
  "title": "Top Candidates Report"
}
```

**Response**: PDF file download

**Filename**: `match_results_{job_id}_{timestamp}.pdf`

### Export Matches as CSV

Generate a CSV file of match results.

**Endpoint**: `POST /api/export/matches/csv`

**Request Body**:
```json
{
  "job_id": "660e8400-e29b-41d4-a716-446655440001",
  "limit": 50,
  "min_score": 50,
  "include_skills": true
}
```

**Response**: CSV file download

**CSV Format**:
```csv
Candidate Name,Match Score,Skill Overlap %,Qualification Level,Matched Skills,Missing Skills,Created At
John Doe,85.5,78.3,Strong Match,"Python,ML,SQL","TensorFlow,Docker",2025-11-18T10:35:00Z
```

### Export Analytics as PDF

Generate a PDF report of analytics data.

**Endpoint**: `POST /api/export/analytics/pdf`

**Request Body**:
```json
{
  "include_top_skills": true,
  "include_candidate_stats": true,
  "include_match_distribution": true,
  "start_date": "2025-10-01",
  "end_date": "2025-11-18",
  "title": "Q4 Analytics Report",
  "top_skills_limit": 20
}
```

**Response**: PDF file download

**Filename**: `analytics_report_{timestamp}.pdf`


## Rate Limiting

**Current Version**: No rate limiting (development mode)

**Future Versions**: Will implement rate limiting
- 100 requests per minute per IP
- 1000 requests per hour per IP
- Batch operations count as 1 request

**Rate Limit Headers**:
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1637251200
```

## Examples

### Complete Workflow Example

```bash
# 1. Upload a resume
RESUME_ID=$(curl -X POST http://localhost:5000/api/documents/upload \
  -F "file=@resume.pdf" \
  -F "candidate_name=John Doe" \
  | jq -r '.id')

# 2. Create a job description
JOB_ID=$(curl -X POST http://localhost:5000/api/jobs \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Senior Python Developer",
    "description": "Looking for Python expert with ML experience",
    "company": "Tech Corp"
  }' \
  | jq -r '.id')

# 3. Match resume to job
curl -X POST http://localhost:5000/api/match/single \
  -H "Content-Type: application/json" \
  -d "{
    \"resume_id\": \"$RESUME_ID\",
    \"job_id\": \"$JOB_ID\",
    \"save_result\": true
  }"

# 4. Get match results
curl "http://localhost:5000/api/match/results/$JOB_ID"

# 5. Export results as PDF
curl -X POST http://localhost:5000/api/export/matches/pdf \
  -H "Content-Type: application/json" \
  -d "{
    \"job_id\": \"$JOB_ID\",
    \"min_score\": 60
  }" \
  --output match_results.pdf
```

### Python Client Example

```python
import requests

BASE_URL = "http://localhost:5000"

# Upload resume
with open("resume.pdf", "rb") as f:
    response = requests.post(
        f"{BASE_URL}/api/documents/upload",
        files={"file": f},
        data={"candidate_name": "John Doe"}
    )
    resume_id = response.json()["id"]

# Create job
response = requests.post(
    f"{BASE_URL}/api/jobs",
    json={
        "title": "Senior Python Developer",
        "description": "Looking for Python expert...",
        "company": "Tech Corp"
    }
)
job_id = response.json()["id"]

# Match resume to job
response = requests.post(
    f"{BASE_URL}/api/match/single",
    json={
        "resume_id": resume_id,
        "job_id": job_id,
        "save_result": True
    }
)
match_result = response.json()

print(f"Match Score: {match_result['match_result']['match_score']}")
print(f"Qualification: {match_result['match_result']['qualification_level']}")
```

### JavaScript/Node.js Client Example

```javascript
const axios = require('axios');
const FormData = require('form-data');
const fs = require('fs');

const BASE_URL = 'http://localhost:5000';

async function matchResume() {
  // Upload resume
  const formData = new FormData();
  formData.append('file', fs.createReadStream('resume.pdf'));
  formData.append('candidate_name', 'John Doe');
  
  const uploadResponse = await axios.post(
    `${BASE_URL}/api/documents/upload`,
    formData,
    { headers: formData.getHeaders() }
  );
  const resumeId = uploadResponse.data.id;
  
  // Create job
  const jobResponse = await axios.post(`${BASE_URL}/api/jobs`, {
    title: 'Senior Python Developer',
    description: 'Looking for Python expert...',
    company: 'Tech Corp'
  });
  const jobId = jobResponse.data.id;
  
  // Match resume to job
  const matchResponse = await axios.post(`${BASE_URL}/api/match/single`, {
    resume_id: resumeId,
    job_id: jobId,
    save_result: true
  });
  
  console.log('Match Score:', matchResponse.data.match_result.match_score);
  console.log('Qualification:', matchResponse.data.match_result.qualification_level);
}

matchResume().catch(console.error);
```

## Additional Resources

- **Swagger/OpenAPI Spec**: Available at `/api/docs` when server is running
- **Postman Collection**: Import from `postman_collection.json` (if available)
- **GitHub Repository**: [Link to repository]
- **Support**: [support@skillmatch-ai.com]

## Changelog

### Version 1.0.0 (2025-11-18)
- Initial API release
- Document management endpoints
- Matching operations
- Job management
- Analytics endpoints
- Export functionality

---

**Last Updated**: November 18, 2025
**API Version**: 1.0.0
