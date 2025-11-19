"""
Unit tests for database models.
Tests model creation, field validation, and relationship mappings.
"""

import sys
import os
from datetime import datetime
from models.database import (
    DatabaseManager, Resume, JobDescription, Skill, MatchResult,
    resume_skills, job_skills, matched_skills
)

def test_model_creation_and_validation():
    """Test model creation and field validation"""
    print("Testing Model Creation and Field Validation...")
    
    # Initialize test database
    db_manager = DatabaseManager('sqlite:///test_models.db')
    db_manager.create_tables()
    session = db_manager.get_session()
    
    try:
        # Test 1: Resume model creation
        print("\n1. Testing Resume model creation...")
        resume = Resume(
            candidate_name="John Doe",
            file_path="/uploads/resume1.pdf",
            raw_text="Sample resume text",
            processed_text="sample resume text"
        )
        session.add(resume)
        session.commit()
        
        assert resume.id is not None, "Resume ID should be auto-generated"
        assert resume.candidate_name == "John Doe"
        assert resume.uploaded_at is not None, "uploaded_at should be auto-set"
        print(f"   ✓ Resume created: {resume.candidate_name} (ID: {resume.id})")
        
        # Test 2: JobDescription model creation
        print("\n2. Testing JobDescription model creation...")
        job = JobDescription(
            title="Software Engineer",
            company="Tech Corp",
            description="Looking for a skilled developer",
            raw_text="Software Engineer position",
            processed_text="software engineer position"
        )
        session.add(job)
        session.commit()
        
        assert job.id is not None
        assert job.title == "Software Engineer"
        assert job.version == 1, "Version should default to 1"
        assert job.created_at is not None
        assert job.updated_at is not None
        print(f"   ✓ Job created: {job.title} at {job.company} (ID: {job.id})")
        
        # Test 3: Skill model creation
        print("\n3. Testing Skill model creation...")
        skill1 = Skill(
            name="Python",
            normalized_name="python",
            category="technical"
        )
        skill2 = Skill(
            name="JavaScript",
            normalized_name="javascript",
            category="technical"
        )
        skill3 = Skill(
            name="Communication",
            normalized_name="communication",
            category="soft_skill"
        )
        session.add_all([skill1, skill2, skill3])
        session.commit()
        
        assert skill1.id is not None
        assert skill1.name == "Python"
        assert skill1.category == "technical"
        print(f"   ✓ Skills created: {skill1.name}, {skill2.name}, {skill3.name}")
        
        # Test 4: MatchResult model creation
        print("\n4. Testing MatchResult model creation...")
        match = MatchResult(
            resume_id=resume.id,
            job_id=job.id,
            match_score=85.5,
            skill_overlap_percentage=75.0,
            qualification_level="Strong Match"
        )
        session.add(match)
        session.commit()
        
        assert match.id is not None
        assert match.match_score == 85.5
        assert match.created_at is not None
        print(f"   ✓ Match created: Score {match.match_score} (ID: {match.id})")
        
        # Test 5: get_qualification_level method
        print("\n5. Testing get_qualification_level method...")
        test_cases = [
            (85, "Strong Match"),
            (75, "Good Match"),
            (50, "Moderate Match"),
            (30, "Weak Match")
        ]
        
        for score, expected_level in test_cases:
            test_match = MatchResult(
                resume_id=resume.id,
                job_id=job.id,
                match_score=score
            )
            calculated_level = test_match.get_qualification_level()
            assert calculated_level == expected_level, \
                f"Score {score} should return '{expected_level}', got '{calculated_level}'"
            print(f"   ✓ Score {score} → {calculated_level}")
        
        # Test 6: Field validation - required fields
        print("\n6. Testing required field validation...")
        try:
            invalid_resume = Resume(file_path="/test.pdf")  # Missing candidate_name
            session.add(invalid_resume)
            session.commit()
            print("   ✗ Should have failed without candidate_name")
            return False
        except Exception as e:
            session.rollback()
            print(f"   ✓ Correctly rejected resume without candidate_name")
        
        try:
            invalid_job = JobDescription(title="Test")  # Missing description
            session.add(invalid_job)
            session.commit()
            print("   ✗ Should have failed without description")
            return False
        except Exception as e:
            session.rollback()
            print(f"   ✓ Correctly rejected job without description")
        
        # Test 7: Unique constraint on skill name
        print("\n7. Testing unique constraint on skill name...")
        try:
            duplicate_skill = Skill(
                name="Python",  # Duplicate
                normalized_name="python",
                category="technical"
            )
            session.add(duplicate_skill)
            session.commit()
            print("   ✗ Should have failed with duplicate skill name")
            return False
        except Exception as e:
            session.rollback()
            print(f"   ✓ Correctly rejected duplicate skill name")
        
        print("\n" + "="*60)
        print("✓ All model creation and validation tests passed!")
        print("="*60)
        
        return True
        
    except Exception as e:
        print(f"\n✗ Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        session.close()


def test_relationship_mappings():
    """Test relationship mappings between models"""
    print("\n\nTesting Relationship Mappings...")
    
    # Initialize test database
    db_manager = DatabaseManager('sqlite:///test_models.db')
    db_manager.drop_tables()
    db_manager.create_tables()
    session = db_manager.get_session()
    
    try:
        # Create test data
        print("\n1. Creating test data...")
        resume1 = Resume(
            candidate_name="Alice Smith",
            file_path="/uploads/alice.pdf",
            raw_text="Python developer",
            processed_text="python developer"
        )
        resume2 = Resume(
            candidate_name="Bob Johnson",
            file_path="/uploads/bob.pdf",
            raw_text="JavaScript developer",
            processed_text="javascript developer"
        )
        
        job1 = JobDescription(
            title="Backend Developer",
            company="Tech Inc",
            description="Python backend position",
            raw_text="Backend developer needed",
            processed_text="backend developer needed"
        )
        
        skill1 = Skill(name="Python", normalized_name="python", category="technical")
        skill2 = Skill(name="JavaScript", normalized_name="javascript", category="technical")
        skill3 = Skill(name="SQL", normalized_name="sql", category="technical")
        
        session.add_all([resume1, resume2, job1, skill1, skill2, skill3])
        session.commit()
        print("   ✓ Test data created")
        
        # Test 2: Resume-Skill relationship
        print("\n2. Testing Resume-Skill many-to-many relationship...")
        resume1.skills.append(skill1)
        resume1.skills.append(skill3)
        resume2.skills.append(skill2)
        session.commit()
        
        # Verify forward relationship
        assert len(resume1.skills) == 2, "Resume1 should have 2 skills"
        assert skill1 in resume1.skills
        assert skill3 in resume1.skills
        print(f"   ✓ Resume1 has {len(resume1.skills)} skills: {[s.name for s in resume1.skills]}")
        
        # Verify backward relationship
        assert resume1 in skill1.resumes
        assert len(skill1.resumes) == 1
        print(f"   ✓ Skill 'Python' is associated with {len(skill1.resumes)} resume(s)")
        
        # Test 3: Job-Skill relationship
        print("\n3. Testing Job-Skill many-to-many relationship...")
        job1.skills.append(skill1)
        job1.skills.append(skill3)
        session.commit()
        
        assert len(job1.skills) == 2
        assert skill1 in job1.skills
        print(f"   ✓ Job has {len(job1.skills)} required skills: {[s.name for s in job1.skills]}")
        
        # Verify backward relationship
        assert job1 in skill1.jobs
        print(f"   ✓ Skill 'Python' is required by {len(skill1.jobs)} job(s)")
        
        # Test 4: Resume-MatchResult relationship
        print("\n4. Testing Resume-MatchResult one-to-many relationship...")
        match1 = MatchResult(
            resume_id=resume1.id,
            job_id=job1.id,
            match_score=90.0,
            qualification_level="Strong Match"
        )
        match2 = MatchResult(
            resume_id=resume1.id,
            job_id=job1.id,
            match_score=85.0,
            qualification_level="Strong Match"
        )
        session.add_all([match1, match2])
        session.commit()
        
        # Refresh to load relationships
        session.refresh(resume1)
        assert len(resume1.match_results) == 2
        print(f"   ✓ Resume has {len(resume1.match_results)} match results")
        
        # Verify backward relationship
        assert match1.resume == resume1
        assert match1.resume.candidate_name == "Alice Smith"
        print(f"   ✓ Match result links back to resume: {match1.resume.candidate_name}")
        
        # Test 5: Job-MatchResult relationship
        print("\n5. Testing Job-MatchResult one-to-many relationship...")
        session.refresh(job1)
        assert len(job1.match_results) == 2
        print(f"   ✓ Job has {len(job1.match_results)} match results")
        
        assert match1.job == job1
        assert match1.job.title == "Backend Developer"
        print(f"   ✓ Match result links back to job: {match1.job.title}")
        
        # Test 6: MatchResult-Skill relationship
        print("\n6. Testing MatchResult-Skill many-to-many relationship...")
        match1.matched_skills.append(skill1)
        match1.matched_skills.append(skill3)
        session.commit()
        
        assert len(match1.matched_skills) == 2
        assert skill1 in match1.matched_skills
        print(f"   ✓ Match has {len(match1.matched_skills)} matched skills: {[s.name for s in match1.matched_skills]}")
        
        # Verify backward relationship
        session.refresh(skill1)
        assert match1 in skill1.match_results
        print(f"   ✓ Skill appears in {len(skill1.match_results)} match result(s)")
        
        # Test 7: Cascade delete - Resume deletion
        print("\n7. Testing cascade delete for Resume...")
        resume_id = resume1.id
        match_count_before = session.query(MatchResult).filter_by(resume_id=resume_id).count()
        print(f"   Match results before delete: {match_count_before}")
        
        session.delete(resume1)
        session.commit()
        
        match_count_after = session.query(MatchResult).filter_by(resume_id=resume_id).count()
        assert match_count_after == 0, "Match results should be deleted with resume"
        print(f"   ✓ Cascade delete worked: {match_count_before} → {match_count_after} match results")
        
        # Test 8: Cascade delete - Job deletion
        print("\n8. Testing cascade delete for Job...")
        job2 = JobDescription(
            title="Frontend Developer",
            company="Web Co",
            description="React developer",
            raw_text="Frontend position",
            processed_text="frontend position"
        )
        session.add(job2)
        session.commit()
        
        match3 = MatchResult(
            resume_id=resume2.id,
            job_id=job2.id,
            match_score=75.0
        )
        session.add(match3)
        session.commit()
        
        job2_id = job2.id
        session.delete(job2)
        session.commit()
        
        orphaned_matches = session.query(MatchResult).filter_by(job_id=job2_id).count()
        assert orphaned_matches == 0, "Match results should be deleted with job"
        print(f"   ✓ Cascade delete worked for job deletion")
        
        # Test 9: Association table data
        print("\n9. Testing association table data...")
        # Query resume_skills association
        from sqlalchemy import select
        stmt = select(resume_skills).where(resume_skills.c.resume_id == resume2.id)
        result = session.execute(stmt).fetchall()
        assert len(result) > 0, "Should have resume-skill associations"
        print(f"   ✓ Found {len(result)} resume-skill association(s)")
        
        # Check relevance_score column
        if result:
            print(f"   ✓ Association includes relevance_score: {result[0].relevance_score}")
        
        print("\n" + "="*60)
        print("✓ All relationship mapping tests passed!")
        print("="*60)
        
        return True
        
    except Exception as e:
        print(f"\n✗ Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        session.close()
        # Clean up test database
        try:
            if os.path.exists('test_models.db'):
                os.remove('test_models.db')
                print("\nCleaned up test database")
        except PermissionError:
            print("\nNote: Could not delete test database (file in use)")


def main():
    """Run all model tests"""
    print("="*60)
    print("RUNNING MODEL VALIDATION TESTS")
    print("="*60)
    
    # Run test suites
    test1_passed = test_model_creation_and_validation()
    test2_passed = test_relationship_mappings()
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    print(f"Model Creation & Validation: {'✓ PASSED' if test1_passed else '✗ FAILED'}")
    print(f"Relationship Mappings:        {'✓ PASSED' if test2_passed else '✗ FAILED'}")
    print("="*60)
    
    all_passed = test1_passed and test2_passed
    if all_passed:
        print("\n✓ ALL TESTS PASSED!")
    else:
        print("\n✗ SOME TESTS FAILED")
    
    return all_passed


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
