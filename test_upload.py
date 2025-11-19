import requests
import json

# Test 1: Upload resume
print("=" * 60)
print("TEST 1: Uploading Resume")
print("=" * 60)

with open("test_resume.txt", "rb") as f:
    files = {"file": ("test_resume.txt", f, "text/plain")}
    data = {
        "candidate_name": "John Doe",
        "process": "true"
    }
    
    response = requests.post(
        "http://localhost:5000/api/documents/upload",
        files=files,
        data=data
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.status_code == 201:
        resume_id = response.json()["id"]
        print(f"\n✓ Resume uploaded successfully! ID: {resume_id}")
    else:
        print("\n✗ Upload failed!")
        exit(1)

# Test 2: Create a job description
print("\n" + "=" * 60)
print("TEST 2: Creating Job Description")
print("=" * 60)

job_data = {
    "title": "Senior Python Developer",
    "company": "Tech Innovations Inc",
    "description": """
We are seeking an experienced Senior Python Developer to join our growing team.

Required Skills:
- Python (5+ years)
- Machine Learning (TensorFlow, PyTorch, scikit-learn)
- Web Development (Flask or Django)
- Cloud platforms (AWS preferred)
- Docker and Kubernetes
- RESTful API development
- PostgreSQL or MongoDB

Preferred Skills:
- React or Vue.js
- CI/CD experience
- Team leadership experience

Responsibilities:
- Design and implement scalable backend services
- Develop machine learning models
- Mentor junior developers
- Collaborate with cross-functional teams
    """,
    "process": True
}

response = requests.post(
    "http://localhost:5000/api/jobs",
    json=job_data
)

print(f"Status Code: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")

if response.status_code == 201:
    job_id = response.json()["id"]
    print(f"\n✓ Job created successfully! ID: {job_id}")
else:
    print("\n✗ Job creation failed!")
    exit(1)

# Test 3: Match resume to job
print("\n" + "=" * 60)
print("TEST 3: Matching Resume to Job")
print("=" * 60)

match_data = {
    "resume_id": resume_id,
    "job_id": job_id,
    "save_result": True
}

response = requests.post(
    "http://localhost:5000/api/match/single",
    json=match_data
)

print(f"Status Code: {response.status_code}")

if response.status_code == 200:
    result = response.json()
    match_result = result["match_result"]
    
    print(f"\n✓ Matching completed successfully!")
    print(f"\nMatch Results:")
    print(f"  - Match Score: {match_result['match_score']:.2f}%")
    print(f"  - Skill Overlap: {match_result['skill_overlap_percentage']:.2f}%")
    print(f"  - Qualification Level: {match_result['qualification_level']}")
    
    print(f"\n  Matched Skills ({len(match_result['matched_skills'])}):")
    for skill in match_result['matched_skills'][:10]:  # Show first 10
        print(f"    ✓ {skill['name']} (relevance: {skill.get('relevance', 0):.2f})")
    
    print(f"\n  Missing Skills ({len(match_result['missing_skills'])}):")
    for skill in match_result['missing_skills'][:10]:  # Show first 10
        print(f"    ✗ {skill['name']} (importance: {skill.get('importance', 0):.2f})")
else:
    print(f"\n✗ Matching failed!")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

print("\n" + "=" * 60)
print("ALL TESTS COMPLETED!")
print("=" * 60)
