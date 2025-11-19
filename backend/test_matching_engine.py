"""
Test script for MatchingEngine functionality.
Tests single matching, batch matching, and persistence.
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from services import MatchingEngine, MatchResult
from repositories import MatchResultRepository
from utils import get_db_session

def test_single_match():
    """Test single resume to job matching"""
    print("\n=== Testing Single Match ===")
    
    # Sample resume and job description
    resume_text = """
    John Doe
    Software Engineer
    
    Skills: Python, JavaScript, React, Node.js, SQL, Docker, AWS
    Experience: 5 years in full-stack development
    
    Built scalable web applications using React and Node.js.
    Implemented RESTful APIs and microservices architecture.
    Experienced with cloud deployment on AWS and containerization with Docker.
    """
    
    job_text = """
    Senior Full Stack Developer
    
    Required Skills:
    - Python
    - JavaScript
    - React
    - Node.js
    - AWS
    - Docker
    - PostgreSQL
    - Kubernetes
    
    We are looking for an experienced full-stack developer to join our team.
    Must have strong experience with React, Node.js, and cloud technologies.
    """
    
    # Create matching engine
    engine = MatchingEngine()
    
    # Perform matching
    result = engine.match_resume_to_job(
        resume_text=resume_text,
        job_text=job_text,
        resume_id="resume_001",
        job_id="job_001"
    )
    
    # Display results
    print(f"Match Score: {result.match_score}")
    print(f"Qualification Level: {result.qualification_level}")
    print(f"Skill Overlap: {result.skill_overlap_percentage}%")
    print(f"Semantic Similarity: {result.semantic_similarity:.3f}")
    print(f"\nMatched Skills ({len(result.matched_skills)}):")
    for skill in result.matched_skills[:5]:
        print(f"  - {skill.name} ({skill.category})")
    print(f"\nMissing Skills ({len(result.missing_skills)}):")
    for skill in result.missing_skills[:5]:
        print(f"  - {skill.name} ({skill.category})")
    
    # Get summary
    summary = engine.get_match_summary(result)
    print(f"\nSummary:")
    print(f"  Top Matched: {', '.join(summary['top_matched_skills'])}")
    print(f"  Top Missing: {', '.join(summary['top_missing_skills'])}")
    
    return result


def test_batch_matching():
    """Test batch matching with multiple resumes"""
    print("\n\n=== Testing Batch Matching ===")
    
    # Sample resumes
    resumes = [
        ("resume_001", """
        John Doe - Python, JavaScript, React, Node.js, AWS, Docker
        5 years experience in full-stack development
        """),
        ("resume_002", """
        Jane Smith - Java, Spring Boot, Angular, MySQL, Jenkins
        3 years experience in backend development
        """),
        ("resume_003", """
        Bob Johnson - Python, Django, React, PostgreSQL, AWS, Kubernetes
        7 years experience in web development
        """),
    ]
    
    job_text = """
    Senior Full Stack Developer
    Required: Python, JavaScript, React, Node.js, AWS, Docker, PostgreSQL, Kubernetes
    """
    
    # Create matching engine
    engine = MatchingEngine()
    
    # Progress callback
    def progress_callback(current, total):
        print(f"  Processing: {current}/{total} resumes")
    
    # Perform batch matching
    results = engine.rank_candidates(
        resume_texts=resumes,
        job_text=job_text,
        job_id="job_001",
        use_parallel=False,  # Use sequential for testing
        progress_callback=progress_callback
    )
    
    # Display results
    print(f"\nRanked Candidates ({len(results)}):")
    for i, result in enumerate(results, 1):
        print(f"{i}. Resume {result.resume_id}: {result.match_score:.2f} ({result.qualification_level})")
    
    return results


def test_persistence():
    """Test saving and retrieving match results"""
    print("\n\n=== Testing Persistence ===")
    
    try:
        # Get database session (it's a context manager)
        with get_db_session() as session:
            # Create repository
            repo = MatchResultRepository(session)
        
            # Create a match result
            engine = MatchingEngine()
            result = engine.match_resume_to_job(
                resume_text="Python, JavaScript, React developer with 5 years experience",
                job_text="Looking for Python and React developer",
                resume_id="test_resume_001",
                job_id="test_job_001"
            )
            
            # Save to database
            print("Saving match result to database...")
            db_result = repo.save_match_result(result)
            print(f"Saved with ID: {db_result.id}")
            
            # Retrieve by ID
            print("\nRetrieving match result...")
            retrieved = repo.get_match_by_id(db_result.id)
            if retrieved:
                print(f"Retrieved: Score={retrieved.match_score}, Level={retrieved.qualification_level}")
            
            # Get match details
            details = repo.get_match_details(db_result.id)
            if details:
                print(f"\nMatch Details:")
                print(f"  Match Score: {details['match_score']}")
                print(f"  Matched Skills: {len(details['matched_skills'])}")
            
            # Query matches by job
            print("\nQuerying matches by job...")
            job_matches = repo.get_matches_by_job("test_job_001")
            print(f"Found {len(job_matches)} matches for job")
            
            # Clean up
            print("\nCleaning up...")
            repo.delete_match(db_result.id)
            print("Test match deleted")
            
            print("\nPersistence test completed successfully!")
        
    except Exception as e:
        print(f"\nPersistence test failed: {str(e)}")
        import traceback
        traceback.print_exc()


def main():
    """Run all tests"""
    print("=" * 60)
    print("MatchingEngine Test Suite")
    print("=" * 60)
    
    try:
        # Test single matching
        test_single_match()
        
        # Test batch matching
        test_batch_matching()
        
        # Test persistence
        test_persistence()
        
        print("\n" + "=" * 60)
        print("All tests completed!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\nTest failed with error: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
