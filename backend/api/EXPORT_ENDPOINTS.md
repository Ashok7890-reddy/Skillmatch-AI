# Export API Endpoints

This document describes the export endpoints for generating PDF and CSV reports.

## Base URL
All export endpoints are prefixed with `/api/export`

## Endpoints

### 1. Export Match Results as PDF

**Endpoint:** `POST /api/export/matches/pdf`

**Description:** Generate a PDF report containing match results for a specific job.

**Request Body:**
```json
{
  "job_id": "string (required)",
  "limit": "integer (optional)",
  "min_score": "float (optional)",
  "include_job_info": "boolean (optional, default: true)",
  "title": "string (optional)"
}
```

**Response:**
- **Success (200):** PDF file download
- **Error (400):** Invalid request or missing parameters
- **Error (404):** No match results found
- **Error (500):** Server error

**Example Request:**
```bash
curl -X POST http://localhost:5000/api/export/matches/pdf \
  -H "Content-Type: application/json" \
  -d '{
    "job_id": "job-123",
    "limit": 50,
    "min_score": 60.0,
    "include_job_info": true,
    "title": "Top Candidates Report"
  }' \
  --output match_results.pdf
```

---

### 2. Export Match Results as CSV

**Endpoint:** `POST /api/export/matches/csv`

**Description:** Generate a CSV file containing match results for a specific job.

**Request Body:**
```json
{
  "job_id": "string (required)",
  "limit": "integer (optional)",
  "min_score": "float (optional)",
  "include_skills": "boolean (optional, default: true)"
}
```

**Response:**
- **Success (200):** CSV file download
- **Error (400):** Invalid request or missing parameters
- **Error (404):** No match results found
- **Error (500):** Server error

**Example Request:**
```bash
curl -X POST http://localhost:5000/api/export/matches/csv \
  -H "Content-Type: application/json" \
  -d '{
    "job_id": "job-123",
    "limit": 100,
    "include_skills": true
  }' \
  --output match_results.csv
```

**CSV Format:**
```
Rank,Candidate Name,Resume ID,Match Score (%),Skill Overlap (%),Qualification Level,Created At,Matched Skills,Missing Skills
1,John Doe,resume-456,85.50,78.30,Strong Match,2025-11-18T10:30:00,Python, JavaScript, React,Docker, Kubernetes
```

---

### 3. Export Analytics as PDF

**Endpoint:** `POST /api/export/analytics/pdf`

**Description:** Generate a PDF report containing analytics data including top skills, candidate statistics, and match score distribution.

**Request Body:**
```json
{
  "include_top_skills": "boolean (optional, default: true)",
  "include_candidate_stats": "boolean (optional, default: true)",
  "include_match_distribution": "boolean (optional, default: true)",
  "start_date": "string (optional, format: YYYY-MM-DD)",
  "end_date": "string (optional, format: YYYY-MM-DD)",
  "job_id": "string (optional)",
  "title": "string (optional)",
  "top_skills_limit": "integer (optional, default: 20)"
}
```

**Response:**
- **Success (200):** PDF file download
- **Error (400):** Invalid request or date format
- **Error (404):** No analytics data available
- **Error (500):** Server error

**Example Request:**
```bash
curl -X POST http://localhost:5000/api/export/analytics/pdf \
  -H "Content-Type: application/json" \
  -d '{
    "include_top_skills": true,
    "include_candidate_stats": true,
    "include_match_distribution": true,
    "start_date": "2025-01-01",
    "end_date": "2025-11-18",
    "title": "Q1-Q4 2025 Analytics Report",
    "top_skills_limit": 30
  }' \
  --output analytics_report.pdf
```

---

## Error Response Format

All endpoints return errors in the following format:

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error message",
    "details": {
      "additional": "context"
    }
  }
}
```

### Common Error Codes

- `INVALID_REQUEST`: Request body is not valid JSON
- `MISSING_PARAMETER`: Required parameter is missing
- `INVALID_PARAMETER`: Parameter value is invalid
- `INVALID_DATE_FORMAT`: Date format is incorrect
- `NO_DATA`: No data available for the specified filters
- `DATABASE_ERROR`: Database operation failed
- `EXPORT_ERROR`: Export generation failed
- `INTERNAL_ERROR`: Unexpected server error

---

## File Naming Convention

Generated files follow this naming pattern:

- **Match Results PDF:** `match_results_{job_id}_{timestamp}.pdf`
- **Match Results CSV:** `match_results_{job_id}_{timestamp}.csv`
- **Analytics PDF:** `analytics_report_{timestamp}.pdf`

Where `{timestamp}` is in format `YYYYMMDD_HHMMSS` (UTC).

---

## Notes

1. All dates should be in ISO format (YYYY-MM-DD) or full ISO datetime format
2. PDF reports include professional formatting with tables and headers
3. CSV exports use UTF-8 encoding
4. Large exports may take several seconds to generate
5. Files are generated on-demand and not cached
6. The `send_file` function automatically sets proper HTTP headers for file downloads

---

## Integration with Frontend

Frontend applications should:

1. Make POST requests with appropriate JSON body
2. Handle the binary file response
3. Trigger browser download using blob URLs or direct download
4. Show loading indicators during export generation
5. Handle error responses appropriately

**Example JavaScript/React:**

```javascript
async function exportMatchesPDF(jobId) {
  try {
    const response = await fetch('/api/export/matches/pdf', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        job_id: jobId,
        include_job_info: true
      })
    });
    
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.error.message);
    }
    
    // Create blob and download
    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `match_results_${jobId}.pdf`;
    document.body.appendChild(a);
    a.click();
    window.URL.revokeObjectURL(url);
    document.body.removeChild(a);
  } catch (error) {
    console.error('Export failed:', error);
    alert('Failed to export: ' + error.message);
  }
}
```
