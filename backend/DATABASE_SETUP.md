# Database Setup Guide

## Overview

SkillMatch AI uses SQLAlchemy ORM with SQLite (default) or PostgreSQL for data persistence.

## Database Models

The system includes the following models:

- **Resume**: Stores candidate resume information
- **JobDescription**: Stores job posting details
- **Skill**: Stores skill entities with categories
- **MatchResult**: Stores matching analysis results
- **Association Tables**: resume_skills, job_skills, matched_skills

## Setup Instructions

### 1. Configure Database Connection

Edit the `.env` file in the backend directory:

```bash
# For SQLite (default)
DATABASE_URL=sqlite:///skillmatch.db

# For PostgreSQL
DATABASE_URL=postgresql://user:password@localhost:5432/skillmatch
```

### 2. Initialize Database

Create all tables:

```bash
python backend/utils/db_init.py
```

To drop existing tables and recreate:

```bash
python backend/utils/db_init.py --drop
```

### 3. Seed Sample Data

Populate the database with sample skills:

```bash
python backend/utils/db_seed.py
```

This will add 66+ sample skills across categories:
- Technical skills (programming languages, frameworks, databases, cloud)
- Tools (IDEs, project management)
- Soft skills (communication, leadership)
- Certifications

## Database Schema

### Resumes Table
- `id`: UUID primary key
- `candidate_name`: Candidate's name
- `file_path`: Path to uploaded resume file
- `raw_text`: Extracted text from document
- `processed_text`: Preprocessed text
- `uploaded_at`: Upload timestamp

### Job Descriptions Table
- `id`: UUID primary key
- `title`: Job title
- `company`: Company name
- `description`: Job description text
- `raw_text`: Original text
- `processed_text`: Preprocessed text
- `created_at`: Creation timestamp
- `updated_at`: Last update timestamp
- `version`: Version number

### Skills Table
- `id`: UUID primary key
- `name`: Skill name
- `normalized_name`: Lowercase normalized name
- `category`: Skill category (technical, soft_skill, tool, certification)

### Match Results Table
- `id`: UUID primary key
- `resume_id`: Foreign key to resumes
- `job_id`: Foreign key to job_descriptions
- `match_score`: Match score (0-100)
- `skill_overlap_percentage`: Percentage of overlapping skills
- `qualification_level`: Qualification level (Strong/Good/Moderate/Weak Match)
- `created_at`: Analysis timestamp

## Using the Database in Code

### Get a Database Session

```python
from utils import get_db_session

# Using context manager (recommended)
with get_db_session() as session:
    skills = session.query(Skill).all()
    # Session is automatically committed and closed
```

### Direct Database Manager Access

```python
from utils import get_db_manager

db_manager = get_db_manager()
session = db_manager.get_session()

try:
    # Your database operations
    session.commit()
except Exception:
    session.rollback()
    raise
finally:
    session.close()
```

### Creating Records

```python
from models import Resume, Skill
from utils import get_db_session

with get_db_session() as session:
    # Create a new resume
    resume = Resume(
        candidate_name="John Doe",
        file_path="/uploads/john_doe_resume.pdf",
        raw_text="Resume content...",
        processed_text="Processed content..."
    )
    session.add(resume)
    
    # Query skills
    python_skill = session.query(Skill).filter_by(name="Python").first()
    
    # Associate skill with resume
    if python_skill:
        resume.skills.append(python_skill)
```

## Troubleshooting

### Database Locked Error (SQLite)
If you encounter "database is locked" errors, ensure:
- Only one process is writing to the database at a time
- Close all database connections properly
- Consider using PostgreSQL for production

### Missing Tables
Run the initialization script:
```bash
python backend/utils/db_init.py
```

### Reset Database
To completely reset the database:
```bash
python backend/utils/db_init.py --drop
python backend/utils/db_seed.py
```

## Migration to PostgreSQL

For production, it's recommended to use PostgreSQL:

1. Install PostgreSQL
2. Create a database: `createdb skillmatch`
3. Update `.env`:
   ```
   DATABASE_URL=postgresql://username:password@localhost:5432/skillmatch
   ```
4. Run initialization: `python backend/utils/db_init.py`
5. Seed data: `python backend/utils/db_seed.py`
