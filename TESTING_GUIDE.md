# SkillMatch AI - Testing Guide

## ✅ System Status

**All services are running and configured correctly!**

- ✅ Backend API: http://localhost:5000
- ✅ Frontend UI: http://localhost:3000
- ✅ Database: SQLite (skillmatch.db)
- ✅ NLP Models: Loaded (spaCy + BERT)

---

## 🔧 Issues Fixed

### 1. **Double `/api` Prefix Issue** ✅ FIXED
**Problem**: API calls were going to `/api/api/...` instead of `/api/...`

**Solution**: 
- Updated `.env.development` to include `/api` in base URL
- Removed `/api` prefix from all service files
- All API endpoints now work correctly

### 2. **API Endpoint Paths** ✅ FIXED
Updated all service files:
- `documentService.js` - Resume upload endpoints
- `jobService.js` - Job management endpoints  
- `matchService.js` - Matching endpoints
- `analyticsService.js` - Analytics endpoints

---

## 🧪 How to Test

### Step 1: Open the Application
1. Open your browser
2. Go to: **http://localhost:3000**
3. You should see the SkillMatch AI homepage

### Step 2: Upload a Resume
1. Click on **"Upload"** in the navigation
2. Click **"Click to upload"** or drag and drop a file
3. Select a resume file (PDF, TXT, or DOCX)
4. Click **"Upload Files"**
5. ✅ You should see "Successfully uploaded" message

**Test Files Available:**
- `test_resume.txt` - Text resume
- `test_resume.pdf` - PDF resume (created by script)

### Step 3: Create/Enter Job Description
1. In the right panel, enter a job description
2. Or click **"Select from saved jobs"** if you have any
3. Example job description:
```
Senior Python Developer

Required Skills:
- Python (5+ years)
- Machine Learning (TensorFlow, PyTorch)
- Flask or Django
- AWS, Docker, Kubernetes
- PostgreSQL or MongoDB

Responsibilities:
- Develop backend services
- Build ML models
- Mentor junior developers
```

### Step 4: Start Matching
1. Click **"Start Matching"** button
2. Wait 3-10 seconds for AI processing
3. ✅ You should see match results with:
   - Match Score (0-100%)
   - Skill Overlap percentage
   - Qualification Level
   - Matched Skills list
   - Missing Skills list

### Step 5: View Results
1. Results page shows ranked candidates
2. Click on a candidate to see detailed analysis
3. View skill breakdown by category
4. See recommendations

---

## 📊 Expected Results

### Good Match (60-79%)
- Candidate has most required skills
- Some skill gaps but trainable
- Recommended for consideration

### Strong Match (80-100%)
- Excellent skill alignment
- Few or no skill gaps
- Highly recommended for interview

### Moderate Match (40-59%)
- Some relevant skills
- Significant skill gaps
- Review carefully

### Weak Match (0-39%)
- Few matching skills
- Not recommended for this role

---

## 🎯 Test Scenarios

### Scenario 1: Perfect Match
**Resume**: Python developer with ML, AWS, Docker
**Job**: Senior Python Developer with ML and cloud
**Expected**: 75-85% match score

### Scenario 2: Partial Match
**Resume**: JavaScript developer with React, Node.js
**Job**: Python Developer with ML
**Expected**: 30-50% match score

### Scenario 3: Batch Upload
1. Upload 3-5 resumes
2. Enter one job description
3. Click "Start Matching"
4. See all candidates ranked by score

---

## 🐛 Troubleshooting

### Issue: "Either resume_id or resume_text must be provided"
**Status**: ✅ FIXED
**Cause**: Double `/api` prefix in API calls
**Solution**: Already applied - restart frontend if you still see this

### Issue: Upload fails
**Check**:
1. File size < 16MB
2. File type is PDF, TXT, or DOCX
3. Backend is running (http://localhost:5000/health should return 200)

### Issue: Matching takes too long
**Normal**: 3-10 seconds per resume
**If longer**: 
- Check backend logs for errors
- Reduce number of resumes
- Restart backend if needed

### Issue: No skills extracted
**Check**:
1. Resume/job has clear skill mentions
2. Text was extracted properly (check text_length in response)
3. NLP models are loaded (check backend startup logs)

---

## 🔍 Backend API Testing

You can test the backend directly using the Python script:

```bash
# Run the comprehensive test
backend\venv\Scripts\python.exe test_pdf_matching.py
```

This will:
1. Upload a PDF resume
2. Create a job description
3. Perform AI matching
4. Show detailed results

---

## 📝 API Endpoints Reference

### Documents
- `POST /api/documents/upload` - Upload resume
- `GET /api/documents/{id}` - Get document details
- `DELETE /api/documents/{id}` - Delete document

### Jobs
- `POST /api/jobs` - Create job
- `GET /api/jobs` - List all jobs
- `GET /api/jobs/{id}` - Get job details
- `PUT /api/jobs/{id}` - Update job
- `DELETE /api/jobs/{id}` - Delete job

### Matching
- `POST /api/match/single` - Match one resume to job
- `POST /api/match/batch` - Match multiple resumes
- `GET /api/match/results/{job_id}` - Get all matches for job
- `GET /api/match/details/{match_id}` - Get detailed analysis

### Analytics
- `GET /api/analytics/skills/top` - Top skills
- `GET /api/analytics/skills/trends` - Skill trends
- `GET /api/analytics/candidates/stats` - Statistics
- `GET /api/analytics/matches/distribution` - Score distribution

---

## ✨ Features Working

✅ Resume upload (PDF, DOCX, TXT)
✅ Text extraction from documents
✅ Automatic skill extraction (NLP)
✅ Job description creation
✅ AI-powered matching (BERT embeddings)
✅ Match score calculation
✅ Skill overlap analysis
✅ Skill gap identification
✅ Qualification level assessment
✅ Batch processing
✅ Results ranking
✅ Detailed match analysis

---

## 🚀 Next Steps

1. **Test with your own resumes** - Upload real PDF resumes
2. **Create real job descriptions** - Add your actual job postings
3. **View analytics** - Check the Dashboard page for insights
4. **Export reports** - Generate PDF/CSV reports
5. **Manage jobs** - Save and reuse job descriptions

---

## 📞 Support

If you encounter any issues:
1. Check backend logs: Look at the terminal running the backend
2. Check frontend console: Open browser DevTools (F12)
3. Verify services are running: Both backend and frontend processes
4. Restart if needed: Stop and start both services

---

**Last Updated**: November 18, 2025
**Version**: 1.0.0
**Status**: ✅ All Systems Operational
