# Export Endpoints - Quick Start Guide

## Overview
Three export endpoints have been implemented to generate downloadable reports in PDF and CSV formats.

## Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/export/matches/pdf` | POST | Export match results as PDF |
| `/api/export/matches/csv` | POST | Export match results as CSV |
| `/api/export/analytics/pdf` | POST | Export analytics data as PDF |

## Quick Examples

### 1. Export Match Results as PDF

**Request:**
```bash
POST /api/export/matches/pdf
Content-Type: application/json

{
  "job_id": "your-job-id",
  "limit": 50,
  "min_score": 60.0,
  "include_job_info": true,
  "title": "Top Candidates Report"
}
```

**Response:** PDF file download

---

### 2. Export Match Results as CSV

**Request:**
```bash
POST /api/export/matches/csv
Content-Type: application/json

{
  "job_id": "your-job-id",
  "include_skills": true,
  "limit": 100
}
```

**Response:** CSV file download

---

### 3. Export Analytics as PDF

**Request:**
```bash
POST /api/export/analytics/pdf
Content-Type: application/json

{
  "include_top_skills": true,
  "include_candidate_stats": true,
  "include_match_distribution": true,
  "start_date": "2025-01-01",
  "end_date": "2025-11-18",
  "title": "Analytics Report"
}
```

**Response:** PDF file download

---

## Testing

### Start the Server
```bash
cd backend
python app.py
```

### Run Tests
```bash
python test_export_endpoints.py
```

### Manual Test with cURL
```bash
# Export matches as PDF
curl -X POST http://localhost:5000/api/export/matches/pdf \
  -H "Content-Type: application/json" \
  -d '{"job_id": "test-job-1"}' \
  --output results.pdf

# Export matches as CSV
curl -X POST http://localhost:5000/api/export/matches/csv \
  -H "Content-Type: application/json" \
  -d '{"job_id": "test-job-1"}' \
  --output results.csv

# Export analytics as PDF
curl -X POST http://localhost:5000/api/export/analytics/pdf \
  -H "Content-Type: application/json" \
  -d '{"include_top_skills": true}' \
  --output analytics.pdf
```

---

## Frontend Integration

### JavaScript/React Example
```javascript
async function exportReport(endpoint, payload, filename) {
  try {
    const response = await fetch(`/api/export/${endpoint}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.error.message);
    }
    
    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    window.URL.revokeObjectURL(url);
    document.body.removeChild(a);
  } catch (error) {
    console.error('Export failed:', error);
    alert('Failed to export: ' + error.message);
  }
}

// Usage
exportReport('matches/pdf', { job_id: 'job-123' }, 'results.pdf');
exportReport('matches/csv', { job_id: 'job-123' }, 'results.csv');
exportReport('analytics/pdf', { include_top_skills: true }, 'analytics.pdf');
```

---

## Common Parameters

### Match Export Parameters
- `job_id` (required): Job ID to export matches for
- `limit` (optional): Max number of results
- `min_score` (optional): Minimum match score filter
- `include_job_info` (optional): Include job details in PDF
- `include_skills` (optional): Include skills in CSV
- `title` (optional): Custom report title

### Analytics Export Parameters
- `include_top_skills` (optional): Include top skills section
- `include_candidate_stats` (optional): Include statistics section
- `include_match_distribution` (optional): Include distribution section
- `start_date` (optional): Filter start date (YYYY-MM-DD)
- `end_date` (optional): Filter end date (YYYY-MM-DD)
- `job_id` (optional): Filter by specific job
- `title` (optional): Custom report title
- `top_skills_limit` (optional): Number of top skills to show

---

## Error Handling

All endpoints return errors in this format:
```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable message",
    "details": {}
  }
}
```

Common error codes:
- `MISSING_PARAMETER`: Required parameter missing
- `INVALID_PARAMETER`: Invalid parameter value
- `INVALID_DATE_FORMAT`: Date format incorrect
- `NO_DATA`: No data found for filters
- `DATABASE_ERROR`: Database operation failed
- `EXPORT_ERROR`: Export generation failed

---

## File Naming

Generated files follow these patterns:
- Match PDF: `match_results_{job_id}_{timestamp}.pdf`
- Match CSV: `match_results_{job_id}_{timestamp}.csv`
- Analytics PDF: `analytics_report_{timestamp}.pdf`

Timestamp format: `YYYYMMDD_HHMMSS` (UTC)

---

## Documentation

For detailed documentation, see:
- **API Reference:** `EXPORT_ENDPOINTS.md`
- **Implementation Details:** `EXPORT_IMPLEMENTATION_SUMMARY.md`
- **Test Suite:** `test_export_endpoints.py`

---

## Support

For issues or questions:
1. Check the error response for details
2. Review the API documentation
3. Check server logs for detailed error traces
4. Verify the Flask app is running
5. Ensure database has data for the requested filters
