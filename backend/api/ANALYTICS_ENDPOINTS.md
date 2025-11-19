# Analytics Endpoints Documentation

## Overview

The analytics endpoints provide aggregated insights and statistics across candidates, jobs, and matches in the SkillMatch AI system.

## Endpoints

### 1. GET /api/analytics/skills/top

Get the most frequently occurring skills across resumes, jobs, or both.

**Query Parameters:**
- `limit` (optional): Maximum number of skills to return (default: 10, max: 100)
- `source` (optional): Data source - 'resumes', 'jobs', or 'all' (default: 'resumes')
- `category` (optional): Filter by skill category
- `start_date` (optional): Filter by date >= start_date (format: YYYY-MM-DD)
- `end_date` (optional): Filter by date <= end_date (format: YYYY-MM-DD)

**Response:**
```json
{
  "skills": [
    {
      "skill_id": "uuid",
      "name": "Python",
      "normalized_name": "python",
      "category": "technical",
      "count": 45,
      "percentage": 23.5
    }
  ],
  "count": 10,
  "filters": {
    "source": "resumes",
    "category": null,
    "start_date": null,
    "end_date": null
  }
}
```

### 2. GET /api/analytics/skills/trends

Get skill demand trends over time.

**Query Parameters:**
- `start_date` (optional): Start date (format: YYYY-MM-DD, default: 90 days ago)
- `end_date` (optional): End date (format: YYYY-MM-DD, default: today)
- `interval` (optional): Time interval - 'day', 'week', or 'month' (default: 'week')
- `source` (optional): Data source - 'resumes' or 'jobs' (default: 'jobs')
- `top_n` (optional): Number of top skills to track (default: 10, max: 20)

**Response:**
```json
{
  "trends": {
    "skills": ["Python", "JavaScript", "React"],
    "data": [
      {
        "date": "2024-01-01",
        "skill_counts": {
          "Python": 15,
          "JavaScript": 12,
          "React": 8
        }
      }
    ]
  },
  "filters": {
    "start_date": "2024-01-01T00:00:00",
    "end_date": "2024-03-31T00:00:00",
    "interval": "week",
    "source": "jobs",
    "top_n": 10
  }
}
```

### 3. GET /api/analytics/candidates/stats

Get candidate pool statistics.

**Query Parameters:**
- `job_id` (optional): Filter by specific job
- `start_date` (optional): Filter by date >= start_date (format: YYYY-MM-DD)
- `end_date` (optional): Filter by date <= end_date (format: YYYY-MM-DD)

**Response:**
```json
{
  "statistics": {
    "total_candidates": 150,
    "total_resumes_processed": 200,
    "average_match_score": 67.5,
    "match_score_distribution": {
      "strong_match": 25,
      "good_match": 50,
      "moderate_match": 45,
      "weak_match": 30
    },
    "total_matches": 150,
    "unique_skills_count": 120,
    "average_skills_per_resume": 8.5
  },
  "filters": {
    "job_id": null,
    "start_date": null,
    "end_date": null
  }
}
```

### 4. GET /api/analytics/matches/distribution

Get match score distribution in buckets.

**Query Parameters:**
- `job_id` (optional): Filter by specific job
- `start_date` (optional): Filter by date >= start_date (format: YYYY-MM-DD)
- `end_date` (optional): Filter by date <= end_date (format: YYYY-MM-DD)
- `bucket_size` (optional): Size of score buckets (default: 10, max: 50)

**Response:**
```json
{
  "distribution": [
    {
      "range": "0-10",
      "min_score": 0,
      "max_score": 10,
      "count": 5,
      "percentage": 3.3
    },
    {
      "range": "10-20",
      "min_score": 10,
      "max_score": 20,
      "count": 8,
      "percentage": 5.3
    }
  ],
  "filters": {
    "job_id": null,
    "start_date": null,
    "end_date": null,
    "bucket_size": 10
  }
}
```

## Error Responses

All endpoints return consistent error responses:

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error message",
    "details": {}
  }
}
```

**Common Error Codes:**
- `INVALID_PARAMETER` (400): Invalid query parameter value
- `INVALID_DATE_FORMAT` (400): Invalid date format
- `ANALYTICS_ERROR` (500): Analytics engine error
- `INTERNAL_ERROR` (500): Unexpected server error

## Implementation Details

### Analytics Engine Service

The `AnalyticsEngine` class (`backend/services/analytics_engine.py`) provides the core analytics functionality:

- `get_top_skills()`: Aggregates skill frequencies from resumes and/or jobs
- `get_skill_trends()`: Tracks skill demand over time with configurable intervals
- `get_candidate_statistics()`: Calculates comprehensive candidate pool metrics
- `get_match_score_distribution()`: Analyzes match score distributions

### Date Range Filtering

All endpoints support date range filtering using `start_date` and `end_date` parameters:
- Dates should be in `YYYY-MM-DD` format or ISO 8601 format
- Date filtering applies to the relevant timestamp field (uploaded_at for resumes, created_at for jobs/matches)

### Performance Considerations

- The analytics engine uses optimized SQL queries with proper indexing
- Results are calculated on-demand (no caching implemented yet)
- For large datasets, consider implementing caching for frequently accessed analytics

## Testing

Run the test script to verify all endpoints:

```bash
cd backend
python test_analytics_direct.py
```

This will test all endpoints with various parameters and error conditions.
