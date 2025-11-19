# SkillMatch AI - User Guide for Recruiters

## Welcome to SkillMatch AI

SkillMatch AI is an intelligent recruitment platform that uses artificial intelligence to help you find the best candidates for your job openings. This guide will walk you through all the features and show you how to get the most out of the platform.

## Table of Contents

1. [Getting Started](#getting-started)
2. [Uploading Resumes](#uploading-resumes)
3. [Managing Job Descriptions](#managing-job-descriptions)
4. [Matching Candidates](#matching-candidates)
5. [Understanding Match Scores](#understanding-match-scores)
6. [Viewing Match Results](#viewing-match-results)
7. [Analytics Dashboard](#analytics-dashboard)
8. [Exporting Reports](#exporting-reports)
9. [Best Practices](#best-practices)
10. [Troubleshooting](#troubleshooting)
11. [FAQs](#faqs)

## Getting Started

### Accessing the Platform

1. Open your web browser
2. Navigate to: `http://localhost:3000` (or your organization's URL)
3. You'll see the SkillMatch AI homepage with navigation menu

### Main Navigation

The platform has four main sections:

- **Upload**: Upload resumes and job descriptions
- **Results**: View candidate match results
- **Dashboard**: Analytics and insights
- **Jobs**: Manage saved job descriptions

## Uploading Resumes

### Supported File Formats

SkillMatch AI accepts the following resume formats:
- PDF (.pdf)
- Microsoft Word (.docx)
- Plain Text (.txt)

### How to Upload Resumes

1. Click on **Upload** in the navigation menu
2. Click the **Choose Files** button or drag and drop files into the upload area
3. Select one or more resume files from your computer
4. The system will automatically:
   - Extract text from the documents
   - Process and clean the text
   - Extract skills and qualifications
   - Store the resume for matching

### Upload Tips

- **File Size**: Maximum 16MB per file
- **Multiple Files**: You can upload up to 50 resumes at once
- **File Names**: Use descriptive names (e.g., "John_Doe_Resume.pdf")
- **Quality**: Ensure PDFs are text-based, not scanned images
- **Format**: Well-formatted resumes produce better results

### What Happens After Upload?

Once uploaded, the system:
1. Extracts all text content
2. Identifies skills, technologies, and qualifications
3. Categorizes skills (technical, soft skills, certifications)
4. Generates a semantic representation for matching
5. Stores the resume in the database


## Managing Job Descriptions

### Creating a New Job Description

1. Navigate to the **Jobs** page
2. Click **Create New Job** button
3. Fill in the job details:
   - **Job Title**: e.g., "Senior Python Developer"
   - **Company Name**: Your organization name
   - **Job Description**: Paste or type the full job description
4. Click **Save Job**

The system will automatically:
- Extract required skills from the description
- Categorize skills by type
- Generate a semantic representation
- Save the job for future use

### Viewing Saved Jobs

1. Go to the **Jobs** page
2. Browse your list of saved job descriptions
3. Use the search bar to find specific jobs
4. Filter by company or date created

### Editing a Job Description

1. Click on a job from the list
2. Click the **Edit** button
3. Make your changes
4. Click **Save Changes**
5. The system will reprocess the job and update skill extraction

### Deleting a Job

1. Click on a job from the list
2. Click the **Delete** button
3. Confirm the deletion
4. Note: This will not delete associated match results

## Matching Candidates

### Single Job Matching

To match candidates against a job description:

1. Go to the **Upload** page
2. Ensure you have uploaded resumes
3. Either:
   - Select a saved job from the dropdown, OR
   - Paste a job description in the text area
4. Click **Match Candidates**
5. Wait for processing (typically 5-30 seconds)
6. View results on the **Results** page

### Batch Processing

For large candidate pools:

1. Upload all resumes first (up to 50 at a time)
2. Select or enter your job description
3. Click **Match All Candidates**
4. The system processes candidates in parallel
5. Results appear ranked by match score

### Processing Time

- Single resume: ~5 seconds
- 10 resumes: ~10-15 seconds
- 50 resumes: ~30-45 seconds

Processing time depends on:
- Resume length and complexity
- Job description length
- Server load


## Understanding Match Scores

### What is a Match Score?

The match score is a percentage (0-100) that represents how well a candidate's resume aligns with the job requirements. It combines:

1. **Semantic Similarity** (60% weight)
   - Overall meaning and context match
   - Experience relevance
   - Domain expertise alignment

2. **Skill Overlap** (40% weight)
   - Specific skills match
   - Technology stack alignment
   - Qualification requirements

### Qualification Levels

Match scores are categorized into four levels:

#### Strong Match (80-100)
- **Meaning**: Excellent candidate, highly recommended
- **Characteristics**:
  - Has most or all required skills
  - Relevant experience and background
  - Strong semantic alignment
- **Action**: Priority interview candidate

#### Good Match (60-79)
- **Meaning**: Solid candidate, worth considering
- **Characteristics**:
  - Has majority of required skills
  - Some skill gaps but trainable
  - Good overall fit
- **Action**: Consider for interview

#### Moderate Match (40-59)
- **Meaning**: Partial fit, may need development
- **Characteristics**:
  - Has some required skills
  - Significant skill gaps
  - Moderate alignment
- **Action**: Review carefully, consider for junior roles

#### Weak Match (0-39)
- **Meaning**: Poor fit for this role
- **Characteristics**:
  - Few matching skills
  - Different domain or experience
  - Low alignment
- **Action**: Not recommended for this position

### Skill Overlap Percentage

This metric shows what percentage of the job's required skills the candidate possesses:

- **90-100%**: Has nearly all required skills
- **70-89%**: Has most required skills
- **50-69%**: Has about half the required skills
- **Below 50%**: Missing many required skills

### How Matching Works

The AI system:

1. **Extracts Skills**: Identifies technical skills, soft skills, certifications, and tools from both resume and job description

2. **Normalizes Terms**: Recognizes synonyms and variations
   - "JS" = "JavaScript"
   - "ML" = "Machine Learning"
   - "React.js" = "React"

3. **Generates Embeddings**: Creates semantic representations using advanced NLP models (BERT)

4. **Calculates Similarity**: Compares semantic meaning and skill overlap

5. **Ranks Candidates**: Orders results by match score


## Viewing Match Results

### Results Page Overview

After matching, you'll see a ranked list of candidates with:
- Candidate name
- Match score (percentage)
- Qualification level (color-coded)
- Match date

### Sorting and Filtering

**Sort by**:
- Match Score (highest to lowest)
- Candidate Name (alphabetical)
- Date Matched (newest first)

**Filter by**:
- Qualification Level (Strong, Good, Moderate, Weak)
- Minimum Score (e.g., show only 70%+)
- Date Range

### Viewing Detailed Analysis

Click on any candidate to see:

#### 1. Overview Section
- Candidate name
- Overall match score
- Qualification level
- Skill overlap percentage

#### 2. Matched Skills
Skills the candidate has that match the job requirements:
- Skill name
- Category (Technical, Soft Skill, Certification)
- Relevance score (how important for this role)

**Example**:
```
✓ Python (Technical) - Relevance: 95%
✓ Machine Learning (Technical) - Relevance: 88%
✓ Team Leadership (Soft Skill) - Relevance: 75%
```

#### 3. Missing Skills (Skill Gaps)
Skills required by the job that the candidate doesn't have:
- Skill name
- Category
- Importance score (how critical for the role)

**Example**:
```
✗ TensorFlow (Technical) - Importance: 75%
✗ Docker (Technical) - Importance: 65%
✗ AWS (Technical) - Importance: 60%
```

#### 4. Skill Categories Breakdown
Visual breakdown showing:
- Technical Skills: 12 matched
- Soft Skills: 5 matched
- Certifications: 2 matched
- Tools: 8 matched

### Interpreting Results

**High Match Score + High Skill Overlap**:
- Excellent candidate
- Has the right skills and experience
- Priority for interview

**High Match Score + Lower Skill Overlap**:
- Good semantic fit
- May have transferable skills
- Review detailed skills to assess

**Lower Match Score + High Skill Overlap**:
- Has technical skills
- May lack experience or context
- Consider for junior positions

**Both Low**:
- Not a good fit for this role
- May be suitable for different positions


## Analytics Dashboard

The Analytics Dashboard provides insights into your candidate pool and hiring trends.

### Top Skills Analysis

**What it shows**: Most frequently occurring skills across all candidates

**How to use it**:
- Identify common skills in your candidate pool
- Understand market availability of skills
- Adjust job requirements based on talent availability

**Visualization**: Bar chart showing skill frequency

**Example Insights**:
- "Python appears in 75% of resumes"
- "React is more common than Angular"
- "Cloud skills (AWS, Azure) are growing"

### Skill Trends Over Time

**What it shows**: How skill demand changes over time

**How to use it**:
- Track emerging technologies
- Identify declining skills
- Plan training programs
- Adjust hiring strategy

**Visualization**: Line chart showing trends

**Time Ranges**:
- Last 30 days
- Last 90 days
- Last 6 months
- Last year
- Custom date range

### Candidate Pool Statistics

**Metrics displayed**:
- **Total Candidates**: Number of resumes processed
- **Average Match Score**: Overall quality of candidate pool
- **Unique Skills**: Total different skills identified
- **Average Skills per Resume**: Skill diversity indicator

**Match Score Distribution**:
- Strong Matches: 15 candidates (25%)
- Good Matches: 25 candidates (42%)
- Moderate Matches: 15 candidates (25%)
- Weak Matches: 5 candidates (8%)

### Skill Word Cloud

**What it shows**: Visual representation of skill frequency

**How to read it**:
- Larger words = more frequent skills
- Colors indicate skill categories
- Click on skills to filter results

### Using Analytics for Decision Making

**Scenario 1: Hard-to-Fill Position**
- Check top skills to see if requirements are too rare
- Review skill trends to identify alternatives
- Consider adjusting requirements

**Scenario 2: Building Training Programs**
- Identify skill gaps across candidates
- Focus training on most-needed skills
- Track improvement over time

**Scenario 3: Market Research**
- Compare your requirements to market availability
- Identify competitive advantages
- Adjust compensation based on skill rarity


## Exporting Reports

### PDF Match Results Report

**When to use**: Share candidate rankings with hiring managers

**How to export**:
1. Go to the **Results** page
2. Click **Export** dropdown
3. Select **Export as PDF**
4. Choose options:
   - Include job description details
   - Minimum score filter
   - Maximum number of candidates
5. Click **Generate PDF**
6. Download the file

**Report includes**:
- Job description summary
- Ranked candidate list
- Match scores and qualification levels
- Matched and missing skills for each candidate
- Generated date and filters applied

**Best for**: Executive summaries, stakeholder presentations

### CSV Match Results Export

**When to use**: Further analysis in Excel or other tools

**How to export**:
1. Go to the **Results** page
2. Click **Export** dropdown
3. Select **Export as CSV**
4. Choose options:
   - Include skills columns
   - Minimum score filter
5. Click **Generate CSV**
6. Download the file

**CSV columns**:
- Candidate Name
- Match Score
- Skill Overlap Percentage
- Qualification Level
- Matched Skills (comma-separated)
- Missing Skills (comma-separated)
- Match Date

**Best for**: Data analysis, integration with ATS, bulk processing

### Analytics PDF Report

**When to use**: Monthly/quarterly hiring reports

**How to export**:
1. Go to the **Dashboard** page
2. Click **Export Analytics**
3. Select date range
4. Choose sections to include:
   - Top Skills
   - Candidate Statistics
   - Match Score Distribution
5. Click **Generate Report**
6. Download the PDF

**Report includes**:
- Executive summary
- Top skills chart
- Candidate pool statistics
- Match score distribution
- Skill trends (if selected)
- Generated date and period covered

**Best for**: Management reports, trend analysis, strategic planning

### Report Tips

- **Regular Exports**: Export weekly/monthly for trend tracking
- **Consistent Filters**: Use same filters for comparable reports
- **Archive Reports**: Keep historical reports for comparison
- **Share Wisely**: PDFs are better for sharing, CSVs for analysis


## Best Practices

### Writing Effective Job Descriptions

**Do**:
- ✓ Be specific about required skills
- ✓ List technologies and tools explicitly
- ✓ Include both technical and soft skills
- ✓ Mention required certifications
- ✓ Describe the role context and responsibilities

**Don't**:
- ✗ Use vague terms like "good communication"
- ✗ List too many "nice-to-have" skills
- ✗ Make descriptions too short (< 100 words)
- ✗ Use internal jargon or acronyms
- ✗ Copy generic templates without customization

**Example - Good Job Description**:
```
Senior Python Developer

We're seeking an experienced Python developer to join our ML team.

Required Skills:
- Python (5+ years)
- Machine Learning (scikit-learn, TensorFlow)
- SQL and database design
- RESTful API development
- Git version control

Preferred Skills:
- Docker and Kubernetes
- AWS or Azure cloud platforms
- React or Vue.js for frontend

Responsibilities:
- Design and implement ML pipelines
- Develop scalable backend services
- Collaborate with data scientists
- Mentor junior developers
```

### Optimizing Resume Uploads

**Resume Quality Matters**:
- Well-formatted resumes produce better results
- PDF format is most reliable
- Ensure text is selectable (not scanned images)
- Standard resume structure helps extraction

**Bulk Upload Strategy**:
1. Organize resumes by role or batch
2. Upload in groups of 20-30 for best performance
3. Use consistent naming: "FirstName_LastName_Role.pdf"
4. Remove duplicate resumes before uploading

### Interpreting Match Scores

**Don't rely solely on scores**:
- Review detailed skill analysis
- Consider transferable skills
- Look at skill categories, not just count
- Factor in experience level

**Context matters**:
- Junior roles: 60%+ may be sufficient
- Senior roles: Look for 75%+ matches
- Specialized roles: Focus on specific skills over overall score
- Career changers: May have lower scores but relevant transferable skills

**Red flags to watch for**:
- High score but missing critical skills
- Low skill overlap despite high score (may indicate generic resume)
- All skills matched but low score (may indicate lack of depth)

### Using Analytics Effectively

**Regular Review**:
- Check analytics weekly or monthly
- Track trends over time
- Compare across different roles
- Identify patterns in successful hires

**Data-Driven Decisions**:
- Adjust job requirements based on market availability
- Identify training needs for internal candidates
- Benchmark against industry standards
- Plan recruitment campaigns around skill availability

**Continuous Improvement**:
- Refine job descriptions based on match quality
- Update skill requirements as technology evolves
- Track which skills correlate with successful hires
- Share insights with hiring managers


## Troubleshooting

### Upload Issues

**Problem**: "File format not supported"
- **Solution**: Ensure file is PDF, DOCX, or TXT
- Check file extension is correct
- Try converting to PDF if using other formats

**Problem**: "File too large"
- **Solution**: Maximum file size is 16MB
- Compress PDF or remove images
- Split large documents

**Problem**: "No text extracted from PDF"
- **Solution**: PDF may be scanned image
- Use OCR software to convert to text-based PDF
- Or manually copy text to TXT file

### Matching Issues

**Problem**: "Matching takes too long"
- **Solution**: 
  - Reduce batch size (try 20-30 resumes instead of 50)
  - Check server load
  - Simplify job description if very long
  - Contact administrator if persistent

**Problem**: "All scores are very low"
- **Solution**:
  - Review job description - may be too specific
  - Check if skills are clearly stated
  - Verify resume quality and format
  - Consider if requirements are too stringent

**Problem**: "Scores seem inaccurate"
- **Solution**:
  - Review detailed skill analysis
  - Check if synonyms are being recognized
  - Verify job description clarity
  - Report specific cases to administrator

### Results Issues

**Problem**: "Can't see match results"
- **Solution**:
  - Ensure matching completed successfully
  - Check Results page filters
  - Verify job ID is correct
  - Refresh the page

**Problem**: "Missing skills not showing"
- **Solution**:
  - Click on candidate for detailed view
  - Ensure job description has clear skill requirements
  - Check if skills were extracted from job description

### Export Issues

**Problem**: "PDF export fails"
- **Solution**:
  - Try reducing number of candidates
  - Check if results exist for the job
  - Try CSV export instead
  - Clear browser cache

**Problem**: "CSV file won't open in Excel"
- **Solution**:
  - Save file with .csv extension
  - Use Excel's "Import Data" feature
  - Check file encoding (should be UTF-8)

### General Issues

**Problem**: "Page won't load"
- **Solution**:
  - Check internet connection
  - Refresh the page (F5 or Ctrl+R)
  - Clear browser cache
  - Try different browser
  - Contact IT support

**Problem**: "Changes not saving"
- **Solution**:
  - Check for error messages
  - Ensure all required fields are filled
  - Try again after a few minutes
  - Contact administrator if persistent


## FAQs

### General Questions

**Q: How accurate is the matching?**
A: The AI system uses state-of-the-art NLP models (BERT) and achieves high accuracy in skill extraction and semantic matching. However, it should be used as a tool to assist decision-making, not replace human judgment.

**Q: Can I match one resume to multiple jobs?**
A: Yes! Upload the resume once, then match it against different job descriptions. The system will generate separate match results for each job.

**Q: How long are resumes stored?**
A: Resumes are stored indefinitely unless manually deleted. You can delete resumes from the Documents page at any time.

**Q: Is my data secure?**
A: Yes. All data is stored securely and encrypted. Access is controlled through authentication (when enabled). Consult your IT department for specific security policies.

### Matching Questions

**Q: Why do some candidates have high scores but missing critical skills?**
A: The match score combines semantic similarity (overall fit) and skill overlap. A candidate might have strong relevant experience (high semantic score) but lack specific technologies. Always review the detailed skill analysis.

**Q: Can the system recognize skill synonyms?**
A: Yes! The system recognizes common synonyms and variations:
- "JS" = "JavaScript"
- "ML" = "Machine Learning"
- "React.js" = "React"
- "AWS" = "Amazon Web Services"

**Q: What if a resume has skills not in the job description?**
A: Additional skills don't negatively impact the score. They're simply not counted in the skill overlap calculation. This allows candidates with broader skill sets to still match well.

**Q: How are soft skills evaluated?**
A: Soft skills (leadership, communication, teamwork) are extracted and matched just like technical skills. However, they're often harder to quantify from resumes, so the system focuses more on explicit mentions.

### Technical Questions

**Q: What file formats are supported?**
A: PDF (.pdf), Microsoft Word (.docx), and Plain Text (.txt) files are supported.

**Q: What's the maximum file size?**
A: 16MB per file. Most resumes are well under 1MB.

**Q: How many resumes can I upload at once?**
A: You can upload up to 50 resumes in a single batch. For larger volumes, upload in multiple batches.

**Q: Can I upload resumes in languages other than English?**
A: Currently, the system is optimized for English resumes. Other languages may not be processed accurately.

**Q: How long does processing take?**
A: 
- Single resume: ~5 seconds
- 10 resumes: ~10-15 seconds
- 50 resumes: ~30-45 seconds

### Analytics Questions

**Q: How often is analytics data updated?**
A: Analytics data is updated in real-time as new resumes are uploaded and matches are performed.

**Q: Can I export analytics data?**
A: Yes! You can export analytics as PDF reports from the Dashboard page.

**Q: What time period does the analytics cover?**
A: By default, analytics show all-time data. You can filter by custom date ranges (last 30 days, 90 days, etc.).

**Q: Why don't I see any analytics data?**
A: Analytics require at least some resumes to be uploaded and processed. Upload resumes and perform matches to generate analytics data.

### Best Practices Questions

**Q: Should I include "nice-to-have" skills in job descriptions?**
A: Yes, but clearly distinguish between required and preferred skills. The system will match on all skills, so too many "nice-to-have" skills may lower match scores unnecessarily.

**Q: How do I handle career changers or candidates from different backgrounds?**
A: Look beyond the overall score. Review the detailed skill analysis and matched skills. Career changers may have transferable skills that aren't perfectly captured by the score.

**Q: What's a good minimum score threshold?**
A: It depends on the role:
- Entry-level: 50-60%
- Mid-level: 60-75%
- Senior-level: 75%+
- Highly specialized: 80%+

**Q: How can I improve match quality?**
A: 
1. Write clear, detailed job descriptions
2. List specific skills and technologies
3. Ensure resumes are well-formatted
4. Use standard industry terminology
5. Regularly review and refine job descriptions

## Getting Help

### Support Resources

- **Documentation**: This user guide and API documentation
- **In-App Help**: Click the "?" icon in the top right corner
- **Email Support**: support@skillmatch-ai.com
- **Knowledge Base**: [Link to knowledge base]

### Reporting Issues

When reporting issues, please include:
1. What you were trying to do
2. What happened instead
3. Error messages (if any)
4. Screenshots (if applicable)
5. Browser and version
6. Date and time of issue

### Feature Requests

We welcome feedback and feature requests! Contact us at:
- Email: feedback@skillmatch-ai.com
- Feature request form: [Link to form]

---

**Thank you for using SkillMatch AI!**

We're committed to helping you find the best candidates efficiently and effectively. If you have any questions or feedback, please don't hesitate to reach out.

**Last Updated**: November 18, 2025
**Version**: 1.0.0
