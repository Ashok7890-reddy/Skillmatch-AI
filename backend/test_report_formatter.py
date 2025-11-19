"""
Test script for ReportFormatter functionality
"""
from datetime import datetime
from services.report_formatter import ReportFormatter, ReportFormatterError


def test_format_match_results():
    """Test formatting match results."""
    print("Testing format_match_results...")
    
    formatter = ReportFormatter()
    
    # Sample match results as dictionaries
    match_results = [
        {
            'id': 'match-1',
            'resume_id': 'resume-1',
            'job_id': 'job-1',
            'candidate_name': 'John Doe',
            'match_score': 85.5,
            'skill_overlap_percentage': 75.3,
            'qualification_level': 'Strong Match',
            'matched_skills': [
                {'name': 'Python', 'category': 'technical', 'relevance_score': 0.95},
                {'name': 'Machine Learning', 'category': 'technical', 'relevance_score': 0.88}
            ],
            'missing_skills': [
                {'name': 'Docker', 'category': 'tool', 'relevance_score': 0.0}
            ],
            'created_at': datetime.utcnow()
        },
        {
            'id': 'match-2',
            'resume_id': 'resume-2',
            'job_id': 'job-1',
            'candidate_name': 'Jane Smith',
            'match_score': 72.8,
            'skill_overlap_percentage': 65.0,
            'qualification_level': 'Good Match',
            'matched_skills': [
                {'name': 'JavaScript', 'category': 'technical', 'relevance_score': 0.90}
            ],
            'missing_skills': [
                {'name': 'React', 'category': 'technical', 'relevance_score': 0.0},
                {'name': 'TypeScript', 'category': 'technical', 'relevance_score': 0.0}
            ],
            'created_at': datetime.utcnow()
        }
    ]
    
    # Format the results
    formatted = formatter.format_match_results(match_results, include_metadata=True, sort_by_score=True)
    
    print(f"✓ Formatted {len(formatted)} match results")
    print(f"  - First candidate: {formatted[0]['candidate_name']} (Score: {formatted[0]['match_score']}%)")
    print(f"  - Second candidate: {formatted[1]['candidate_name']} (Score: {formatted[1]['match_score']}%)")
    print(f"  - Matched skills for first: {len(formatted[0]['matched_skills'])}")
    print(f"  - Missing skills for first: {len(formatted[0]['missing_skills'])}")
    
    return True


def test_format_analytics_data():
    """Test formatting analytics data."""
    print("\nTesting format_analytics_data...")
    
    formatter = ReportFormatter()
    
    # Sample analytics data
    analytics_data = {
        'top_skills': [
            {'skill_name': 'Python', 'count': 45, 'percentage': 75.0},
            {'skill_name': 'JavaScript', 'count': 38, 'percentage': 63.3},
            {'skill_name': 'SQL', 'count': 32, 'percentage': 53.3}
        ],
        'candidate_stats': {
            'total_resumes': 60,
            'total_matches': 120,
            'average_match_score': 68.5,
            'unique_skills': 150,
            'avg_skills_per_resume': 12.5,
            'total_jobs': 10
        },
        'match_distribution': [
            {'range': '80-100', 'count': 25, 'percentage': 20.8},
            {'range': '60-79', 'count': 45, 'percentage': 37.5},
            {'range': '40-59', 'count': 35, 'percentage': 29.2},
            {'range': '0-39', 'count': 15, 'percentage': 12.5}
        ]
    }
    
    # Format the analytics data
    formatted = formatter.format_analytics_data(analytics_data, include_metadata=True)
    
    print(f"✓ Formatted analytics data")
    print(f"  - Top skills: {len(formatted['top_skills'])}")
    print(f"  - Total resumes: {formatted['candidate_stats']['total_resumes']}")
    print(f"  - Average match score: {formatted['candidate_stats']['average_match_score']}%")
    print(f"  - Distribution buckets: {len(formatted['match_distribution'])}")
    print(f"  - Generated at: {formatted.get('generated_at', 'N/A')}")
    
    return True


def test_add_metadata():
    """Test adding metadata to reports."""
    print("\nTesting add_metadata...")
    
    formatter = ReportFormatter()
    
    data = {
        'results': [1, 2, 3],
        'count': 3
    }
    
    # Add metadata
    result = formatter.add_metadata(
        data,
        title='Test Report',
        description='This is a test report',
        author='Test User',
        version='1.0'
    )
    
    print(f"✓ Added metadata to report")
    print(f"  - Title: {result['metadata']['title']}")
    print(f"  - Description: {result['metadata']['description']}")
    print(f"  - Author: {result['metadata']['author']}")
    print(f"  - Generated at: {result['metadata']['generated_at']}")
    
    return True


def test_format_job_info():
    """Test formatting job information."""
    print("\nTesting format_job_info...")
    
    formatter = ReportFormatter()
    
    # Sample job as dictionary
    job = {
        'id': 'job-123',
        'title': 'Senior Python Developer',
        'company': 'Tech Corp',
        'description': 'We are looking for an experienced Python developer...',
        'created_at': datetime.utcnow(),
        'version': 1
    }
    
    # Format job info
    formatted = formatter.format_job_info(job)
    
    print(f"✓ Formatted job information")
    print(f"  - Job ID: {formatted['id']}")
    print(f"  - Title: {formatted['title']}")
    print(f"  - Company: {formatted['company']}")
    print(f"  - Version: {formatted['version']}")
    
    return True


def test_error_handling():
    """Test error handling."""
    print("\nTesting error handling...")
    
    formatter = ReportFormatter()
    
    try:
        # Try to format invalid data
        formatter.format_match_results(None)
        print("✗ Should have raised an error")
        return False
    except ReportFormatterError as e:
        print(f"✓ Correctly raised ReportFormatterError: {e.message}")
        return True
    except Exception as e:
        print(f"✗ Raised unexpected error: {type(e).__name__}: {str(e)}")
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("ReportFormatter Test Suite")
    print("=" * 60)
    
    tests = [
        test_format_match_results,
        test_format_analytics_data,
        test_add_metadata,
        test_format_job_info,
        test_error_handling
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"✗ Test failed with exception: {type(e).__name__}: {str(e)}")
            failed += 1
    
    print("\n" + "=" * 60)
    print(f"Test Results: {passed} passed, {failed} failed")
    print("=" * 60)
    
    return failed == 0


if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)
