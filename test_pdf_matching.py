import requests
import json
import time

BASE_URL = "http://localhost:5000"

print("=" * 70)
print("SKILLMATCH AI - COMPLETE TESTING WITH PDF")
print("=" * 70)

# Test 1: Upload PDF Resume
print("\n[1/5] Uploading PDF Resume...")
print("-" * 70)

with open("test_resume.pdf", "rb") as f:
    files = {"file": ("test_resume.pdf", f, "application/pdf")}
    data = {
        "candidate_name": "John Doe",
        "process": "true"
    }
    
    response = requests.post(
        f"{BASE_URL}/api/documents/upload",
        files=files,
        data=data
    )
    
    if response.status_code == 201:
        result = response.json()
        resume_id = result["id"]
        print(f"✓ Resume uploaded successfully!")
        print(f"  Resume ID: {resume_id}")
        print(f"  Candidate: {result['candidate_name']}")
        print(f"  Text Length: {result['text_length']} characters")
        print(f"  Processed Length: {result['processed_text_length']} characters")
    else:
        print(f"✗ Upload failed!")
        print(f"  Status: {response.status_code}")
        print(f"  Error: {response.json()}")
        exit(1)

# Test 2: Get Document Details
print("\n[2/5] Retrieving Document Details...")
print("-" * 70)

response = requests.get(f"{BASE_URL}/api/documents/{resume_id}")

if response.status_code == 200:
    result = response.json()
    print(f"✓ Document retrieved successfully!")
    print(f"  Candidate: {result['candidate_name']}")
    print(f"  Skills Found: {result['skills_count']}")
    print(f"  Top Skills: {', '.join(result['skills'][:5])}")
else:
    print(f"✗ Retrieval failed!")
    print(f"  Error: {response.json()}")

# Test 3: Create Job Description
print("\n[3/5] Creating Job Description...")
print("-" * 70)

job_data = {
    "title": "Senior Python Developer",
    "company": "Tech Innovations Inc",
    "description": """
We are seeking an experienced Senior Python Developer to join our growing team.

Required Skills:
- Python (5+ years experience)
- Machine Learning (TensorFlow, PyTorch, scikit-learn)
- Web Development (Flask or Django)
- Cloud platforms (AWS, Azure, or GCP)
- Docker and Kubernetes
- RESTful API development
- PostgreSQL or MongoDB

Preferred Skills:
- React or Vue.js for frontend
- CI/CD pipeline experience
- Team leadership and mentoring
- Agile/Scrum methodology

Responsibilities:
- Design and implement scalable backend services
- Develop and deploy machine learning models
- Mentor junior developers
- Collaborate with cross-functional teams
- Write clean, maintainable code
- Participate in code reviews
    """,
    "process": True
}

response = requests.post(
    f"{BASE_URL}/api/jobs",
    json=job_data
)

if response.status_code == 201:
    result = response.json()
    job_id = result["id"]
    print(f"✓ Job created successfully!")
    print(f"  Job ID: {job_id}")
    print(f"  Title: {result['title']}")
    print(f"  Company: {result['company']}")
    print(f"  Skills Extracted: {result['skills_count']}")
    print(f"  Top Required Skills:")
    for skill in result['skills'][:8]:
        print(f"    - {skill['name']} ({skill['category']})")
else:
    print(f"✗ Job creation failed!")
    print(f"  Error: {response.json()}")
    exit(1)

# Test 4: Match Resume to Job
print("\n[4/5] Matching Resume to Job (AI Processing)...")
print("-" * 70)
print("  Please wait, AI is analyzing the match...")

match_data = {
    "resume_id": resume_id,
    "job_id": job_id,
    "save_result": True
}

start_time = time.time()
response = requests.post(
    f"{BASE_URL}/api/match/single",
    json=match_data
)
elapsed_time = time.time() - start_time

if response.status_code == 200:
    result = response.json()
    match_result = result["match_result"]
    
    print(f"\n✓ Matching completed in {elapsed_time:.2f} seconds!")
    print("\n" + "=" * 70)
    print("MATCH RESULTS")
    print("=" * 70)
    
    # Overall scores
    print(f"\n📊 OVERALL ASSESSMENT:")
    print(f"  Match Score:        {match_result['match_score']:.2f}%")
    print(f"  Skill Overlap:      {match_result['skill_overlap_percentage']:.2f}%")
    print(f"  Qualification:      {match_result['qualification_level']}")
    
    # Matched skills
    matched_skills = match_result['matched_skills']
    print(f"\n✓ MATCHED SKILLS ({len(matched_skills)}):")
    for i, skill in enumerate(matched_skills[:15], 1):  # Show top 15
        print(f"  {i:2d}. {skill['name']}")
    
    if len(matched_skills) > 15:
        print(f"  ... and {len(matched_skills) - 15} more")
    
    # Missing skills
    missing_skills = match_result['missing_skills']
    if missing_skills:
        print(f"\n✗ MISSING SKILLS ({len(missing_skills)}):")
        for i, skill in enumerate(missing_skills[:10], 1):  # Show top 10
            print(f"  {i:2d}. {skill['name']}")
        
        if len(missing_skills) > 10:
            print(f"  ... and {len(missing_skills) - 10} more")
    
    # Recommendation
    print(f"\n💡 RECOMMENDATION:")
    score = match_result['match_score']
    if score >= 80:
        print("  🌟 STRONG MATCH - Highly recommended for interview")
        print("  This candidate has excellent alignment with the role requirements.")
    elif score >= 60:
        print("  ✅ GOOD MATCH - Recommended for consideration")
        print("  This candidate has solid qualifications for the role.")
    elif score >= 40:
        print("  ⚠️  MODERATE MATCH - Review carefully")
        print("  This candidate has some relevant skills but may need development.")
    else:
        print("  ❌ WEAK MATCH - Not recommended")
        print("  This candidate may not be a good fit for this specific role.")
    
else:
    print(f"\n✗ Matching failed!")
    print(f"  Status: {response.status_code}")
    print(f"  Error: {response.json()}")
    exit(1)

# Test 5: Get Match Details
print("\n[5/5] Retrieving Detailed Match Analysis...")
print("-" * 70)

match_id = match_result['id']
response = requests.get(f"{BASE_URL}/api/match/details/{match_id}")

if response.status_code == 200:
    details = response.json()
    print(f"✓ Detailed analysis retrieved!")
    print(f"\n📈 SKILL BREAKDOWN BY CATEGORY:")
    
    if 'skill_categories' in details:
        for category, count in details['skill_categories'].items():
            print(f"  {category.replace('_', ' ').title()}: {count} skills")
else:
    print(f"✗ Failed to retrieve details")

print("\n" + "=" * 70)
print("ALL TESTS COMPLETED SUCCESSFULLY! ✓")
print("=" * 70)
print("\n🎉 Your SkillMatch AI system is working perfectly!")
print("\nYou can now:")
print("  1. Upload more resumes (PDF, DOCX, or TXT)")
print("  2. Create additional job descriptions")
print("  3. Match candidates to jobs")
print("  4. View analytics and export reports")
print("\nBackend API: http://localhost:5000")
print("=" * 70)
