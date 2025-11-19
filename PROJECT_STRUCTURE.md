# SkillMatch AI - Project Structure

## Overview
This document describes the complete project structure for SkillMatch AI.

## Directory Structure

```
skillmatch-ai/
│
├── backend/                      # Python Backend
│   ├── api/                     # REST API endpoints
│   │   └── __init__.py
│   ├── models/                  # Database models (SQLAlchemy)
│   │   └── __init__.py
│   ├── repositories/            # Data access layer
│   │   └── __init__.py
│   ├── services/                # Business logic services
│   │   └── __init__.py
│   ├── utils/                   # Utility functions
│   │   └── __init__.py
│   ├── __init__.py
│   ├── app.py                   # Flask application entry point
│   ├── config.py                # Configuration settings
│   ├── requirements.txt         # Python dependencies
│   ├── .env.example            # Environment variables template
│   └── .gitignore              # Backend gitignore
│
├── frontend/                    # React Frontend
│   ├── src/
│   │   ├── components/         # Reusable React components
│   │   ├── pages/              # Page components
│   │   ├── services/           # API service layer
│   │   ├── utils/              # Utility functions
│   │   ├── App.jsx             # Main App component
│   │   ├── main.jsx            # Application entry point
│   │   └── index.css           # Global styles with Tailwind
│   ├── index.html              # HTML template
│   ├── package.json            # Node dependencies
│   ├── vite.config.js          # Vite configuration
│   ├── tailwind.config.js      # Tailwind CSS configuration
│   ├── postcss.config.js       # PostCSS configuration
│   ├── .env.example            # Environment variables template
│   └── .gitignore              # Frontend gitignore
│
├── .kiro/                       # Kiro spec files
│   └── specs/
│       └── skillmatch-ai/
│           ├── requirements.md
│           ├── design.md
│           └── tasks.md
│
├── .gitignore                   # Root gitignore
├── README.md                    # Project documentation
├── PROJECT_STRUCTURE.md         # This file
├── setup.bat                    # Windows setup script
└── setup.sh                     # Linux/Mac setup script
```

## Technology Stack

### Backend
- **Flask 3.0.0** - Web framework
- **Flask-CORS 4.0.0** - Cross-origin resource sharing
- **spaCy 3.7.2** - NLP and named entity recognition
- **scikit-learn 1.3.2** - Machine learning algorithms
- **sentence-transformers 2.2.2** - Semantic embeddings (BERT)
- **nltk 3.8.1** - Natural language toolkit
- **pandas 2.1.3** - Data manipulation
- **numpy 1.26.2** - Numerical computing
- **SQLAlchemy 2.0.23** - Database ORM
- **PyPDF2 3.0.1** - PDF text extraction
- **pdfplumber 0.10.3** - Advanced PDF processing
- **python-docx 1.1.0** - DOCX file processing
- **reportlab 4.0.7** - PDF report generation
- **python-dotenv 1.0.0** - Environment variable management

### Frontend
- **React 18.2.0** - UI library
- **React Router DOM 6.20.0** - Client-side routing
- **Vite 5.0.0** - Build tool and dev server
- **Tailwind CSS 3.3.5** - Utility-first CSS framework
- **Axios 1.6.2** - HTTP client
- **Chart.js 4.4.0** - Data visualization
- **react-chartjs-2 5.2.0** - React wrapper for Chart.js
- **D3.js 7.8.5** - Advanced data visualization

## Setup Instructions

### Quick Setup (Automated)

**Windows:**
```bash
setup.bat
```

**Linux/Mac:**
```bash
chmod +x setup.sh
./setup.sh
```

### Manual Setup

#### Backend
1. Navigate to backend directory: `cd backend`
2. Create virtual environment: `python -m venv venv`
3. Activate virtual environment:
   - Windows: `venv\Scripts\activate`
   - Linux/Mac: `source venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Download spaCy model: `python -m spacy download en_core_web_sm`
6. Copy `.env.example` to `.env` and configure
7. Run the application: `python app.py`

Backend will be available at: http://localhost:5000

#### Frontend
1. Navigate to frontend directory: `cd frontend`
2. Install dependencies: `npm install`
3. Copy `.env.example` to `.env` and configure
4. Start development server: `npm run dev`

Frontend will be available at: http://localhost:3000

## Development Workflow

1. **Backend Development**: Work in the `backend/` directory
   - Add API routes in `api/`
   - Define models in `models/`
   - Implement business logic in `services/`
   - Create data access methods in `repositories/`

2. **Frontend Development**: Work in the `frontend/src/` directory
   - Create components in `components/`
   - Build pages in `pages/`
   - Add API calls in `services/`
   - Add utilities in `utils/`

3. **Testing**: Run tests for both backend and frontend
   - Backend: `pytest` (to be configured)
   - Frontend: `npm test` (to be configured)

## Next Steps

Refer to `.kiro/specs/skillmatch-ai/tasks.md` for the implementation plan.

The next task is: **Task 2 - Implement database models and schema**
