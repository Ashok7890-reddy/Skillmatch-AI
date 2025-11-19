# Export and Reporting Service Guide

## Overview

The Export and Reporting Service provides comprehensive functionality for generating PDF and CSV reports from match results and analytics data. It consists of three main components:

1. **ExportService** - Handles PDF and CSV generation
2. **ReportFormatter** - Provides consistent data formatting
3. **Export API Endpoints** - REST API for report generation

## Components

### 1. ExportService

Located in `services/export_service.py`

The ExportService class handles the actual generation of PDF and CSV files using ReportLab for PDFs and Python's csv module for CSV exports.

#### Key Methods

##### `generate_matches_pdf(match_results, job_info, metadata)`

Generates a PDF report for candidate match results.

**Parameters:**
- `match_results` (List[Dict]): List of formatted match result dictionaries
- `job_info` (Optional[Dict]): Job description information
- `metadata` (Optional[Dict]): Report metadata (title, etc.)

**Returns:** PDF content as bytes

**Example:**
```python
from services.export_service import ExportService

export_service = ExportService()

match_results = [
    {
        'candidate_name': 'John Doe',
        'match_score': 85.5,
        'qualification_level': 'Strong Match',
        # ... other fields
    }
]

job_info = {
    'id': 'job-123',
    'title': 'Senior Developer',
    'company': 'Tech Corp'
}

metadata = {
    'title': 'Match Results Report'
}

pdf_bytes = export_service.generate_matches_pdf(
    match_results=match_results,
    job_info=job_info,
    metadata=metadata
)
```

##### `generate_matches_csv(match_results, include_skills)`

Generates a CSV export for match results.

**Parameters:**
- `match_results` (List[Dict]): List of formatted match result dictionaries
- `include_skills` (bool): Whether to include matched/missing skills columns

**Returns:** CSV content as string

**Example:**
```python
csv_content = export_service.generate_matches_csv(
    match_results=match_results,
    include_skills=True
)
```

##### `generate_analytics_pdf(analytics_data, metadata)`

Generates a PDF report for analytics data.

**Parameters:**
- `analytics_data` (Dict): Dictionary containing analytics information
- `metadata` (Optional[Dict]): Report metadata

**Returns:** PDF content as bytes

**Example:**
```python
analytics_data = {
    'top_skills': [...],
    'candidate_stats': {...},
    'match_distribution': [...]
}

pdf_bytes = export_service.generate_analytics_pdf(
    analytics_data=analytics_data,
    metadata={'title': 'Analytics Report'}
)
```

### 2. ReportFormatter

Located in `services/report_formatter.py`

The ReportFormatter class provides consistent formatting for data across different export formats. It handles conversion of ORM objects to dictionaries, timestamp formatting, and data normalization.

#### Key Methods

##### `format_match_results(match_results, include_metadata, sort_by_score)`

Formats match results for export.

**Parameters:**
- `match_results` (List): List of MatchResult objects or dictionaries
- `include_metadata` (bool): Whether to include metadata fields (default: True)
- `sort_by_score` (bool): Whether to sort by match score descending (default: True)

**Returns:** List of formatted match result dictionaries

**Example:**
```python
from services.report_formatter import ReportFormatter

formatter = ReportFormatter()

# Works with ORM objects
matches = match_repo.get_matches_by_job(job_id='job-123')
formatted = formatter.format_match_results(matches)

# Also works with dictionaries
match_dicts = [{'match_score': 85, 'candidate_name': 'John Doe', ...}]
formatted = formatter.format_match_results(match_dicts)
```

##### `format_analytics_data(analytics_data, include_metadata)`

Formats analytics data for export.

**Parameters:**
- `analytics_data` (Dict): Dictionary containing analytics information
- `include_metadata` (bool): Whether to include metadata fields (default: True)

**Returns:** Formatted analytics data dictionary

**Example:**
```python
analytics_data = {
    'top_skills': [...],
    'candidate_stats': {...}
}

formatted = formatter.format_analytics_data(analytics_data)
```

##### `add_metadata(data, title, description, **kwargs)`

Adds metadata to report data.

**Parameters:**
- `data` (Dict): The data dictionary to add metadata to
- `title` (Optional[str]): Report title
- `description` (Optional[str]): Report description
- `**kwargs`: Additional metadata fields

**Returns:** Data dictionary with added metadata

**Example:**
```python
data = {'results': [...]}

result = formatter.add_metadata(
    data,
    title='Monthly Report',
    description='Analytics for November 2025',
    author='System',
    version='1.0'
)
```

##### `format_job_info(job)`

Formats job description information for export.

**Parameters:**
- `job`: JobDescription object or dictionary

**Returns:** Formatted job information dictionary

**Example:**
```python
job = job_repo.get_job('job-123')
formatted_job = formatter.format_job_info(job)
```

### 3. Export API Endpoints

Located in `api/export.py`

REST API endpoints for generating and downloading reports.

#### Endpoints

##### POST `/api/export/matches/pdf`

Export match results as a PDF report.

**Request Body:**
```json
{
  "job_id": "job-123",
  "limit": 50,
  "min_score": 60,
  "include_job_info": true,
  "title": "Custom Report Title"
}
```

**Response:** PDF file download

**Example:**
```bash
curl -X POST http://localhost:5000/api/export/matches/pdf \
  -H "Content-Type: application/json" \
  -d '{"job_id": "job-123"}' \
  --output report.pdf
```

##### POST `/api/export/matches/csv`

Export match results as a CSV file.

**Request Body:**
```json
{
  "job_id": "job-123",
  "limit": 100,
  "min_score": 50,
  "include_skills": true
}
```

**Response:** CSV file download

**Example:**
```bash
curl -X POST http://localhost:5000/api/export/matches/csv \
  -H "Content-Type: application/json" \
  -d '{"job_id": "job-123", "include_skills": true}' \
  --output results.csv
```

##### POST `/api/export/analytics/pdf`

Export analytics data as a PDF report.

**Request Body:**
```json
{
  "include_top_skills": true,
  "include_candidate_stats": true,
  "include_match_distribution": true,
  "start_date": "2025-01-01",
  "end_date": "2025-12-31",
  "job_id": "job-123",
  "title": "Annual Analytics Report",
  "top_skills_limit": 20
}
```

**Response:** PDF file download

**Example:**
```bash
curl -X POST http://localhost:5000/api/export/analytics/pdf \
  -H "Content-Type: application/json" \
  -d '{"include_top_skills": true}' \
  --output analytics.pdf
```

## Usage Examples

### Complete Workflow Example

```python
from services.export_service import ExportService
from services.report_formatter import ReportFormatter
from repositories.match_result_repository import MatchResultRepository
from repositories.job_repository import JobRepository
from models.database import DatabaseManager

# Initialize services
db_manager = DatabaseManager('sqlite:///skillmatch.db')
session = db_manager.get_session()

match_repo = MatchResultRepository(session)
job_repo = JobRepository(session)
formatter = ReportFormatter()
export_service = ExportService()

# Get data
job = job_repo.get_job('job-123')
matches = match_repo.get_matches_by_job('job-123', limit=50)

# Format data
formatted_matches = formatter.format_match_results(matches)
formatted_job = formatter.format_job_info(job)

# Generate PDF
pdf_bytes = export_service.generate_matches_pdf(
    match_results=formatted_matches,
    job_info=formatted_job,
    metadata={'title': 'Top 50 Candidates'}
)

# Save to file
with open('report.pdf', 'wb') as f:
    f.write(pdf_bytes)

# Generate CSV
csv_content = export_service.generate_matches_csv(
    match_results=formatted_matches,
    include_skills=True
)

# Save to file
with open('results.csv', 'w') as f:
    f.write(csv_content)

session.close()
```

### Frontend Integration Example

```javascript
// Export matches as PDF
async function exportMatchesPDF(jobId) {
  try {
    const response = await fetch('/api/export/matches/pdf', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        job_id: jobId,
        include_job_info: true,
        title: 'Candidate Match Results'
      })
    });
    
    if (!response.ok) {
      throw new Error('Export failed');
    }
    
    // Download the file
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
    console.error('Export error:', error);
  }
}

// Export analytics as PDF
async function exportAnalyticsPDF(dateRange) {
  try {
    const response = await fetch('/api/export/analytics/pdf', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        include_top_skills: true,
        include_candidate_stats: true,
        include_match_distribution: true,
        start_date: dateRange.start,
        end_date: dateRange.end,
        title: 'Analytics Report'
      })
    });
    
    if (!response.ok) {
      throw new Error('Export failed');
    }
    
    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `analytics_report.pdf`;
    document.body.appendChild(a);
    a.click();
    window.URL.revokeObjectURL(url);
    document.body.removeChild(a);
  } catch (error) {
    console.error('Export error:', error);
  }
}
```

## Error Handling

Both ExportService and ReportFormatter raise custom exceptions:

- `ExportServiceError` - Raised when PDF/CSV generation fails
- `ReportFormatterError` - Raised when data formatting fails

**Example:**
```python
from services.export_service import ExportService, ExportServiceError
from services.report_formatter import ReportFormatter, ReportFormatterError

try:
    formatter = ReportFormatter()
    formatted = formatter.format_match_results(match_results)
    
    export_service = ExportService()
    pdf = export_service.generate_matches_pdf(formatted)
    
except ReportFormatterError as e:
    print(f"Formatting error: {e.message}")
    print(f"Details: {e.details}")
    
except ExportServiceError as e:
    print(f"Export error: {e.message}")
    print(f"Details: {e.details}")
```

## PDF Report Features

### Match Results PDF

- **Header**: Report title and generation timestamp
- **Job Information**: Job title, company, and ID
- **Summary Statistics**: Total candidates, average score, match distribution
- **Candidate Rankings**: Ranked table with scores and qualification levels
- **Professional Styling**: Color-coded headers, alternating row colors

### Analytics PDF

- **Top Skills Table**: Ranked list of most frequent skills
- **Candidate Statistics**: Key metrics about the candidate pool
- **Match Score Distribution**: Breakdown by score ranges
- **Date Range**: Optional filtering by date range
- **Metadata**: Generation timestamp and report parameters

## CSV Export Features

- **Standard Headers**: Rank, Candidate Name, Resume ID, Match Score, etc.
- **Optional Skills Columns**: Matched Skills and Missing Skills
- **Proper Encoding**: UTF-8 encoding for special characters
- **Excel Compatible**: Can be opened directly in Excel or Google Sheets

## Testing

Run the test suite to verify functionality:

```bash
cd backend
python test_report_formatter.py
```

The test suite covers:
- Match results formatting
- Analytics data formatting
- Metadata addition
- Job information formatting
- Error handling

## Requirements

The export and reporting service requires the following dependencies:

```
reportlab==4.0.7  # PDF generation
```

All other dependencies are Python standard library modules (csv, io, datetime).

## Best Practices

1. **Always use ReportFormatter** before passing data to ExportService
2. **Include metadata** for better report context
3. **Handle errors gracefully** with try-except blocks
4. **Limit result sets** for large datasets to avoid memory issues
5. **Use appropriate file names** with timestamps for downloads
6. **Close database sessions** after generating reports

## Future Enhancements

Potential improvements for future versions:

- Chart and graph generation in PDFs
- Custom PDF templates
- Excel (XLSX) export format
- Email delivery of reports
- Scheduled report generation
- Report caching for frequently requested data
- Custom branding (logos, colors)
- Multi-language support
