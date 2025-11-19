# Implementation Plan

- [x] 1. Set up project structure and dependencies





  - Create backend directory structure (services, models, repositories, api, utils)
  - Create frontend directory structure (components, pages, services, utils)
  - Initialize Python virtual environment and install core dependencies (Flask/FastAPI, spaCy, scikit-learn, sentence-transformers, pandas, SQLAlchemy)
  - Initialize React project with Create React App or Vite
  - Install frontend dependencies (axios, react-router-dom, chart.js or d3.js, tailwind CSS)
  - Create requirements.txt for Python dependencies
  - Create package.json with all frontend dependencies
  - Set up .gitignore files for both backend and frontend
  - _Requirements: 1.1, 1.2, 1.3, 5.1, 5.2, 5.3, 5.4_

- [x] 2. Implement database models and schema




  - [x] 2.1 Create SQLAlchemy ORM models for all entities


    - Write Resume model with fields (id, candidate_name, file_path, raw_text, processed_text, uploaded_at)
    - Write JobDescription model with fields (id, title, company, description, raw_text, processed_text, created_at, updated_at, version)
    - Write Skill model with fields (id, name, normalized_name, category)
    - Write MatchResult model with fields (id, resume_id, job_id, match_score, skill_overlap_percentage, qualification_level, created_at)
    - Create association tables for many-to-many relationships (resume_skills, job_skills, matched_skills)
    - _Requirements: 1.1, 1.2, 2.1, 2.2, 2.3, 9.1, 9.2_
  - [x] 2.2 Create database initialization and migration scripts


    - Write database initialization script to create all tables
    - Implement database connection configuration with environment variables
    - Create seed data script for testing with sample skills
    - _Requirements: 1.1, 1.2_
  - [x] 2.3 Write unit tests for model validation






    - Test model creation and field validation
    - Test relationship mappings between models
    - _Requirements: 1.1, 1.2_

- [x] 3. Build document processing service





  - [x] 3.1 Implement text extraction from multiple file formats


    - Write function to extract text from PDF files using PyPDF2 or pdfplumber
    - Write function to extract text from TXT files
    - Write function to extract text from DOCX files using python-docx
    - Implement file type detection and validation
    - Handle extraction errors and return meaningful error messages
    - _Requirements: 1.1, 8.1, 8.2_
  - [x] 3.2 Implement text preprocessing pipeline


    - Write tokenization function using spaCy or NLTK
    - Implement stopword removal function
    - Implement lemmatization function using spaCy
    - Write text cleaning function (remove special characters, normalize whitespace)
    - Create preprocessing pipeline that chains all steps
    - _Requirements: 5.1_
  - [x] 3.3 Create DocumentProcessor class with validation


    - Implement validate_document method to check file format and size
    - Implement extract_text method that routes to appropriate extractor
    - Implement preprocess_text method that applies preprocessing pipeline
    - Add error handling for unsupported formats and corrupted files
    - _Requirements: 1.1, 8.1, 8.2_
  - [ ] 3.4 Write unit tests for document processing


    - Test text extraction from sample PDF, TXT, and DOCX files
    - Test preprocessing pipeline with various text inputs
    - Test error handling for invalid files
    - _Requirements: 1.1, 5.1, 8.1_

- [x] 4. Build skill extraction and NLP components






  - [x] 4.1 Implement skill extraction using NER


    - Load spaCy NLP model (en_core_web_sm or en_core_web_lg)
    - Write function to extract named entities from text
    - Implement skill categorization logic (technical, soft skills, certifications, tools)
    - Create skill normalization function to handle synonyms (e.g., "JS" -> "JavaScript")
    - Build skill dictionary/taxonomy for common technical skills
    - _Requirements: 5.2, 5.5, 2.1, 2.4_
  - [x] 4.2 Create SkillExtractor class






    - Implement extract_skills method that returns list of Skill objects
    - Implement categorize_skills method that groups skills by category
    - Implement normalize_skill_names method for synonym handling
    - Add confidence scoring for extracted skills
    - _Requirements: 5.2, 2.1, 2.4_
  - [ ] 4.3 Write unit tests for skill extraction


    - Test skill extraction from sample resume text
    - Test skill categorization accuracy
    - Test synonym normalization
    - _Requirements: 5.2, 2.1_

- [x] 5. Implement embedding generation and similarity calculation




  - [x] 5.1 Create EmbeddingGenerator class


    - Initialize sentence-transformers model (e.g., 'all-MiniLM-L6-v2' or 'bert-base-uncased')
    - Implement generate_embedding method for single text
    - Implement batch embedding generation for multiple texts
    - Add TF-IDF feature generation as alternative approach
    - Implement caching mechanism for generated embeddings
    - _Requirements: 5.3, 5.4_
  - [x] 5.2 Create SimilarityCalculator class


    - Implement cosine_similarity method for two vectors
    - Implement calculate_match_score method that returns 0-100 score
    - Implement compute_skill_relevance method for individual skills
    - Add weighted similarity calculation combining multiple features
    - _Requirements: 5.4, 1.5, 4.2_

  - [ ]* 5.3 Write unit tests for embeddings and similarity
    - Test embedding generation for sample texts
    - Test cosine similarity calculation with known vectors
    - Test match score calculation and range validation
    - _Requirements: 5.3, 5.4_

- [x] 6. Build matching engine service





  - [x] 6.1 Create MatchingEngine class with core matching logic


    - Implement match_resume_to_job method that orchestrates full matching pipeline
    - Integrate DocumentProcessor, SkillExtractor, EmbeddingGenerator, and SimilarityCalculator
    - Calculate overall match score combining embedding similarity and skill overlap
    - Implement identify_skill_gaps method to find missing skills
    - Implement identify_matched_skills method to find common skills
    - Generate qualification level based on match score thresholds
    - _Requirements: 1.3, 1.4, 1.5, 2.2, 2.3, 4.1, 4.2, 4.3, 4.4_
  - [x] 6.2 Implement batch matching for multiple candidates


    - Write rank_candidates method that processes multiple resumes
    - Implement parallel processing using multiprocessing for performance
    - Sort results by match score in descending order
    - Add progress tracking for batch operations
    - _Requirements: 1.3, 1.4_

  - [x] 6.3 Create MatchResult data structure and persistence

    - Build MatchResult dataclass with all required fields
    - Implement method to save match results to database
    - Implement method to retrieve match results by job_id or resume_id
    - Add timestamp tracking for all match operations
    - _Requirements: 1.4, 1.5, 2.1, 2.2, 2.3, 2.5_
  - [ ]* 6.4 Write integration tests for matching engine
    - Test end-to-end matching with sample resume and job description
    - Test batch matching with multiple resumes
    - Test skill gap identification accuracy
    - _Requirements: 1.3, 1.4, 2.2, 2.3_

- [x] 7. Implement repository layer for data access








  - [x] 7.1 Create ResumeRepository class


    - Implement create method to save resume to database
    - Implement get_by_id method to retrieve resume
    - Implement list_all method with pagination
    - Implement delete method to remove resume
    - Add methods to save and retrieve resume skills
    - _Requirements: 1.1, 1.2_
  - [x] 7.2 Create JobRepository class


    - Implement create_job method to save job description
    - Implement get_job method to retrieve by ID
    - Implement update_job method with version tracking
    - Implement delete_job method
    - Implement list_jobs method with filtering options
    - Add methods to save and retrieve job required skills
    - _Requirements: 9.1, 9.2, 9.3, 9.4, 9.5_
  - [x] 7.3 Create MatchResultRepository class

    - Implement save_match_result method
    - Implement get_matches_by_job method to retrieve all matches for a job
    - Implement get_match_details method for detailed match info
    - Implement query methods with filtering by score range and date
    - _Requirements: 1.4, 2.1, 2.2, 2.3_
  - [x] 7.4 Create SkillRepository class




    - Implement get_or_create_skill method to avoid duplicates
    - Implement search_skills method for skill lookup
    - Implement get_skill_frequency method for analytics
    - _Requirements: 2.1, 2.4, 3.1, 3.2_

- [-] 8. Build REST API endpoints with Flask/FastAPI


  - [x] 8.1 Create document upload endpoints


    - Implement POST /api/documents/upload endpoint for file upload
    - Add file validation (format, size limits)
    - Save uploaded file to storage and extract text
    - Return document ID and metadata in response
    - Implement GET /api/documents/{id} endpoint to retrieve document info
    - Implement DELETE /api/documents/{id} endpoint
    - Add error handling for all endpoints
    - _Requirements: 1.1, 8.1, 8.2_
  - [x] 8.2 Create matching endpoints


    - Implement POST /api/match/single endpoint for single resume matching
    - Implement POST /api/match/batch endpoint for multiple resumes
    - Implement GET /api/match/results/{job_id} endpoint to list all matches
    - Implement GET /api/match/details/{match_id} endpoint for detailed analysis
    - Add request validation and error responses
    - Implement timeout handling for long-running matches
    - _Requirements: 1.3, 1.4, 4.1, 8.3_
  - [x] 8.3 Create job management endpoints


    - Implement POST /api/jobs endpoint to create job
    - Implement GET /api/jobs endpoint to list jobs with filters
    - Implement GET /api/jobs/{id} endpoint to get job details
    - Implement PUT /api/jobs/{id} endpoint to update job
    - Implement DELETE /api/jobs/{id} endpoint
    - _Requirements: 9.1, 9.2, 9.3, 9.4, 9.5_
  - [x] 8.4 Create analytics endpoints






    - Implement GET /api/analytics/skills/top endpoint for top skills
    - Implement GET /api/analytics/skills/trends endpoint for skill trends
    - Implement GET /api/analytics/candidates/stats endpoint for statistics
    - Implement GET /api/analytics/matches/distribution endpoint
    - Add date range filtering support
    - _Requirements: 3.1, 3.2, 3.3, 3.5_
  - [x] 8.5 Create export endpoints









    - Implement POST /api/export/matches/pdf endpoint
    - Implement POST /api/export/matches/csv endpoint
    - Implement POST /api/export/analytics/pdf endpoint
    - Generate downloadable files with proper headers
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5_
  - [ ]* 8.6 Write API integration tests
    - Test all endpoints with valid and invalid inputs
    - Test error responses and status codes
    - Test file upload and download flows
    - _Requirements: 1.1, 1.3, 9.1, 3.1, 6.1_

- [x] 9. Implement analytics service





  - [x] 9.1 Create AnalyticsEngine class


    - Implement get_top_skills method with aggregation queries
    - Implement get_skill_trends method with time-series data
    - Implement get_candidate_statistics method for pool metrics
    - Implement get_match_score_distribution method
    - Add caching for expensive analytics queries
    - _Requirements: 3.1, 3.2, 3.3, 3.4_
  - [x] 9.2 Implement data aggregation functions


    - Write SQL queries or ORM methods for skill frequency calculation
    - Implement date range filtering logic
    - Create helper functions for statistical calculations
    - _Requirements: 3.1, 3.2, 3.5_
  - [ ]* 9.3 Write unit tests for analytics
    - Test analytics calculations with sample data
    - Test date range filtering
    - Test aggregation accuracy
    - _Requirements: 3.1, 3.2, 3.3_

- [x] 10. Build export and reporting service





  - [x] 10.1 Implement PDF report generation

    - Install and configure ReportLab or WeasyPrint for PDF generation
    - Create PDF template for match results report
    - Implement generate_pdf_report method with formatting
    - Add company logo and header/footer to reports
    - Include charts and visualizations in PDF
    - _Requirements: 6.1, 6.3, 6.4_
  - [x] 10.2 Implement CSV export functionality

    - Write generate_csv_report method for match results
    - Format data with proper headers and columns
    - Handle special characters and encoding
    - _Requirements: 6.1, 6.2_
  - [x] 10.3 Create ReportFormatter class


    - Implement format_match_results method for consistent formatting
    - Implement format_analytics_data method
    - Add timestamp and metadata to all reports
    - _Requirements: 6.1, 6.2, 6.3, 6.4_
-

- [x] 11. Build React frontend structure




  - [x] 11.1 Set up routing and navigation


    - Configure React Router with routes for all pages
    - Create navigation component with links to Upload, Results, Dashboard, Jobs
    - Implement responsive navigation menu
    - _Requirements: 7.3, 7.4_
  - [x] 11.2 Create API service layer


    - Write axios configuration with base URL and interceptors
    - Create API service functions for all backend endpoints
    - Implement error handling and response parsing
    - Add loading state management
    - _Requirements: 1.1, 1.3, 9.1, 3.1, 6.1_
  - [x] 11.3 Set up global state management


    - Configure React Context or Redux for global state
    - Create state slices for resumes, jobs, matches, analytics
    - Implement actions and reducers
    - _Requirements: 1.4, 9.2, 3.1_

- [x] 12. Build file upload UI components





  - [x] 12.1 Create resume upload component


    - Build file input component with drag-and-drop support
    - Implement file validation on client side
    - Show upload progress indicator
    - Display uploaded file list with remove option
    - Add support for multiple file selection
    - _Requirements: 1.1, 8.1_
  - [x] 12.2 Create job description input component


    - Build text area for job description input
    - Add option to select from saved job descriptions
    - Implement character count and validation
    - _Requirements: 1.2, 9.3_
  - [x] 12.3 Create match submission component


    - Build submit button to trigger matching
    - Show loading spinner during processing
    - Display success/error messages
    - Handle timeout scenarios
    - _Requirements: 1.3, 8.3_
  - [ ]* 12.4 Write component tests for upload UI
    - Test file selection and validation
    - Test form submission
    - Test error display
    - _Requirements: 1.1, 1.2, 1.3_

- [x] 13. Build match results display components







  - [x] 13.1 Create candidate list component


    - Display ranked list of candidates with match scores
    - Implement sorting by score, name, or date
    - Add visual indicators for qualification levels (color coding)
    - Show candidate name and match percentage
    - Implement click handler to view details
    - _Requirements: 1.4, 1.5, 4.2_
  - [x] 13.2 Create detailed match view component


    - Display candidate information and full match score
    - Show matched skills with relevance scores in a list or badges
    - Show missing skills highlighted differently
    - Display skill categories separately
    - Add back button to return to list
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5_
  - [x] 13.3 Create skill comparison visualization


    - Build visual representation of skill overlap (Venn diagram or bar chart)
    - Show matched vs missing skills count
    - Add tooltips with skill details on hover
    - _Requirements: 2.2, 2.3, 7.3_
  - [ ]* 13.4 Write component tests for results display
    - Test candidate list rendering
    - Test detail view navigation
    - Test skill display logic
    - _Requirements: 1.4, 2.1, 2.2_

- [x] 14. Build analytics dashboard components




  - [x] 14.1 Create top skills visualization


    - Fetch top skills data from API
    - Build bar chart showing skill frequency using Chart.js or D3.js
    - Add interactive tooltips showing exact counts
    - Implement responsive design for mobile
    - _Requirements: 3.1, 3.2, 3.4, 7.3_
  - [x] 14.2 Create skill trends visualization


    - Fetch trend data from API
    - Build line chart showing skill demand over time
    - Add date range selector for filtering
    - Implement legend for multiple skills
    - _Requirements: 3.3, 3.5, 7.3_
  - [x] 14.3 Create candidate statistics dashboard


    - Display total candidates processed
    - Show average match score
    - Display match score distribution chart (histogram or pie chart)
    - Add summary cards with key metrics
    - _Requirements: 3.1, 3.4, 7.3_
  - [x] 14.4 Create skill word cloud visualization


    - Generate word cloud from skill frequency data
    - Size words based on frequency
    - Add color coding by skill category
    - Make words clickable to filter results
    - _Requirements: 3.1, 3.4, 7.3_
  - [ ]* 14.5 Write component tests for dashboard
    - Test data fetching and rendering
    - Test chart interactions
    - Test responsive behavior
    - _Requirements: 3.1, 3.4, 7.3_

- [x] 15. Build job management UI





  - [x] 15.1 Create job list component


    - Display all saved jobs in a table or card layout
    - Show job title, company, and creation date
    - Add search and filter functionality
    - Implement pagination for large lists
    - _Requirements: 9.2, 7.4_
  - [x] 15.2 Create job creation/edit form


    - Build form with fields for title, company, description
    - Add validation for required fields
    - Implement save and cancel buttons
    - Show success message on save
    - _Requirements: 9.1, 9.4_
  - [x] 15.3 Create job detail view


    - Display full job description
    - Show extracted required skills
    - Add edit and delete buttons
    - Show match history for this job
    - _Requirements: 9.3, 9.4, 9.5_
  - [ ]* 15.4 Write component tests for job management
    - Test job list rendering
    - Test form validation
    - Test CRUD operations
    - _Requirements: 9.1, 9.2, 9.3_
-

- [x] 16. Implement export functionality in UI




  - [x] 16.1 Add export buttons to results page


    - Create export dropdown with PDF and CSV options
    - Implement click handlers to call export API
    - Trigger file download on successful response
    - Show loading indicator during export
    - _Requirements: 6.1, 6.2, 6.5_
  - [x] 16.2 Add export functionality to analytics dashboard


    - Add export button for analytics reports
    - Support PDF export with charts
    - Handle large file downloads
    - _Requirements: 6.3, 6.5_

- [x] 17. Implement responsive design and styling






  - [x] 17.1 Apply consistent styling across all components

    - Set up Tailwind CSS or Material-UI theme
    - Create reusable styled components (buttons, cards, inputs)
    - Implement color scheme and typography
    - Add loading spinners and skeleton screens
    - _Requirements: 7.1, 7.2, 7.4_

  - [x] 17.2 Implement responsive layouts

    - Test all pages on mobile, tablet, and desktop viewports
    - Adjust navigation for mobile (hamburger menu)
    - Make charts and tables responsive
    - Optimize touch interactions for mobile
    - _Requirements: 7.1, 7.2_

  - [x] 17.3 Add accessibility features

    - Ensure proper ARIA labels on interactive elements
    - Implement keyboard navigation
    - Add alt text for images and icons
    - Test with screen readers
    - _Requirements: 7.3, 7.4_

- [x] 18. Implement error handling and user feedback





  - [x] 18.1 Create error boundary component


    - Implement React error boundary to catch component errors
    - Display user-friendly error messages
    - Add retry functionality
    - Log errors for debugging
    - _Requirements: 8.1, 8.2, 8.3, 8.4_
  - [x] 18.2 Add toast notifications


    - Install and configure toast library (react-toastify)
    - Show success toasts for completed actions
    - Show error toasts for failed operations
    - Add info toasts for processing status
    - _Requirements: 8.1, 8.2, 8.3, 8.4_
  - [x] 18.3 Implement form validation feedback


    - Show inline validation errors on forms
    - Highlight invalid fields
    - Display helpful error messages
    - _Requirements: 8.1_

- [x] 19. Set up configuration and environment management




  - [x] 19.1 Create backend configuration


    - Set up environment variables for database URL, secret keys, file paths
    - Create config.py with configuration classes for dev/prod
    - Implement configuration loading and validation
    - _Requirements: 1.1, 1.2, 1.3_
  - [x] 19.2 Create frontend configuration


    - Set up environment variables for API base URL
    - Create .env files for development and production
    - Configure build settings
    - _Requirements: 1.1, 1.3_

- [x] 20. Implement Docker containerization




  - [x] 20.1 Create backend Dockerfile


    - Write Dockerfile for Python backend
    - Install all dependencies and download NLP models
    - Set up proper working directory and entry point
    - Optimize image size with multi-stage builds
    - _Requirements: 1.1, 1.3_
  - [x] 20.2 Create frontend Dockerfile


    - Write Dockerfile for React frontend
    - Build production bundle
    - Serve with nginx
    - _Requirements: 1.4, 7.4_
  - [x] 20.3 Create docker-compose configuration


    - Define services for backend, frontend, and database
    - Set up networking between containers
    - Configure volume mounts for data persistence
    - Add environment variable configuration
    - _Requirements: 1.1, 1.3, 1.4_

- [x] 21. Create documentation and setup instructions






  - [x] 21.1 Write README with setup instructions

    - Document prerequisites (Python, Node.js, Docker)
    - Provide step-by-step installation guide
    - Include commands to run locally and with Docker
    - Add troubleshooting section
    - _Requirements: 1.1, 1.2, 1.3_

  - [x] 21.2 Create API documentation

    - Document all API endpoints with request/response examples
    - Use Swagger/OpenAPI specification
    - Include authentication details
    - _Requirements: 1.1, 1.3, 9.1, 3.1, 6.1_

  - [x] 21.3 Write user guide

    - Create guide for recruiters on how to use the platform
    - Include screenshots of key features
    - Explain match scores and skill analysis
    - _Requirements: 1.1, 1.3, 2.1, 3.1_
