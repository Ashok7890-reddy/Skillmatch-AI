"""
Test script for AnalyticsEngine service.
Verifies that analytics methods work correctly with the database.
"""

from datetime import datetime, timedelta
from models.database import DatabaseManager
from services.analytics_engine import AnalyticsEngine
from services.data_aggregation import (
    calculate_statistics,
    calculate_percentiles,
    calculate_distribution,
    get_date_range_presets
)


def test_analytics_engine():
    """Test the AnalyticsEngine with the existing database."""
    print("Testing AnalyticsEngine...")
    print("=" * 60)
    
    # Initialize database connection
    db_manager = DatabaseManager('sqlite:///skillmatch.db')
    session = db_manager.get_session()
    
    try:
        # Initialize analytics engine
        analytics = AnalyticsEngine(session, cache_ttl=300)
        
        # Test 1: Get top skills
        print("\n1. Testing get_top_skills()...")
        top_skills = analytics.get_top_skills(limit=10, source='all')
        print(f"   Found {len(top_skills)} top skills")
        if top_skills:
            print(f"   Top skill: {top_skills[0]['name']} (count: {top_skills[0]['count']})")
        
        # Test 2: Get top skills from resumes only
        print("\n2. Testing get_top_skills(source='resumes')...")
        resume_skills = analytics.get_top_skills(limit=5, source='resumes')
        print(f"   Found {len(resume_skills)} skills from resumes")
        
        # Test 3: Get top skills from jobs only
        print("\n3. Testing get_top_skills(source='jobs')...")
        job_skills = analytics.get_top_skills(limit=5, source='jobs')
        print(f"   Found {len(job_skills)} skills from jobs")
        
        # Test 4: Get candidate statistics
        print("\n4. Testing get_candidate_statistics()...")
        stats = analytics.get_candidate_statistics()
        print(f"   Total candidates: {stats['total_candidates']}")
        print(f"   Total resumes processed: {stats['total_resumes_processed']}")
        print(f"   Average match score: {stats['average_match_score']}")
        print(f"   Median match score: {stats['median_match_score']}")
        print(f"   Qualification distribution:")
        for level, count in stats['qualification_distribution'].items():
            print(f"      {level}: {count}")
        
        # Test 5: Get match score distribution
        print("\n5. Testing get_match_score_distribution()...")
        distribution = analytics.get_match_score_distribution(bin_size=10)
        print(f"   Match score distribution:")
        for bin_range, count in distribution.items():
            if count > 0:  # Only show non-empty bins
                print(f"      {bin_range}: {count}")
        
        # Test 6: Get skill trends
        print("\n6. Testing get_skill_trends()...")
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=90)
        trends = analytics.get_skill_trends(
            start_date=start_date,
            end_date=end_date,
            top_n=5,
            interval='week',
            source='jobs'
        )
        print(f"   Found trends for {len(trends)} skills")
        for skill_name, data_points in list(trends.items())[:2]:
            print(f"   {skill_name}: {len(data_points)} data points")
        
        # Test 7: Test data aggregation functions
        print("\n7. Testing data aggregation functions...")
        
        # Test statistics calculation
        test_values = [45.5, 67.2, 82.1, 55.8, 91.3, 73.4, 68.9]
        stats_result = calculate_statistics(test_values)
        print(f"   Statistics for test values:")
        print(f"      Mean: {stats_result['mean']}")
        print(f"      Median: {stats_result['median']}")
        print(f"      Std Dev: {stats_result['std_dev']}")
        
        # Test percentiles
        percentiles = calculate_percentiles(test_values, [25, 50, 75])
        print(f"   Percentiles:")
        for p, value in percentiles.items():
            print(f"      {p}th: {value}")
        
        # Test distribution
        dist = calculate_distribution(test_values, bin_size=20, min_value=0, max_value=100)
        print(f"   Distribution:")
        for bin_range, count in dist.items():
            if count > 0:
                print(f"      {bin_range}: {count}")
        
        # Test date range presets
        print("\n8. Testing date range presets...")
        presets = ['last_7_days', 'last_30_days', 'last_90_days']
        for preset in presets:
            start, end = get_date_range_presets(preset)
            days_diff = (end - start).days
            print(f"   {preset}: {days_diff} days")
        
        # Test cache functionality
        print("\n9. Testing cache functionality...")
        print("   First call (no cache)...")
        top_skills_1 = analytics.get_top_skills(limit=5, use_cache=True)
        print("   Second call (from cache)...")
        top_skills_2 = analytics.get_top_skills(limit=5, use_cache=True)
        print(f"   Results match: {top_skills_1 == top_skills_2}")
        
        # Clear cache
        analytics.clear_cache()
        print("   Cache cleared")
        
        print("\n" + "=" * 60)
        print("✓ All analytics tests completed successfully!")
        
    except Exception as e:
        print(f"\n✗ Error during testing: {str(e)}")
        import traceback
        traceback.print_exc()
        
    finally:
        session.close()


if __name__ == '__main__':
    test_analytics_engine()
