"""
Test script for analytics endpoints.
This script tests the analytics API endpoints to ensure they work correctly.
"""
import sys
import requests
from datetime import datetime, timedelta

# Base URL for the API
BASE_URL = "http://localhost:5000/api/analytics"

def test_top_skills():
    """Test GET /api/analytics/skills/top endpoint"""
    print("\n=== Testing GET /api/analytics/skills/top ===")
    
    # Test with default parameters
    response = requests.get(f"{BASE_URL}/skills/top")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    
    # Test with custom parameters
    params = {
        'limit': 5,
        'source': 'resumes',
        'category': 'technical'
    }
    response = requests.get(f"{BASE_URL}/skills/top", params=params)
    print(f"\nWith params {params}:")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    
    # Test with date range
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)
    params = {
        'start_date': start_date.strftime('%Y-%m-%d'),
        'end_date': end_date.strftime('%Y-%m-%d')
    }
    response = requests.get(f"{BASE_URL}/skills/top", params=params)
    print(f"\nWith date range:")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")

def test_skill_trends():
    """Test GET /api/analytics/skills/trends endpoint"""
    print("\n=== Testing GET /api/analytics/skills/trends ===")
    
    # Test with default parameters
    response = requests.get(f"{BASE_URL}/skills/trends")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    
    # Test with custom parameters
    params = {
        'interval': 'week',
        'source': 'jobs',
        'top_n': 5
    }
    response = requests.get(f"{BASE_URL}/skills/trends", params=params)
    print(f"\nWith params {params}:")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")

def test_candidate_stats():
    """Test GET /api/analytics/candidates/stats endpoint"""
    print("\n=== Testing GET /api/analytics/candidates/stats ===")
    
    # Test with default parameters
    response = requests.get(f"{BASE_URL}/candidates/stats")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    
    # Test with date range
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)
    params = {
        'start_date': start_date.strftime('%Y-%m-%d'),
        'end_date': end_date.strftime('%Y-%m-%d')
    }
    response = requests.get(f"{BASE_URL}/candidates/stats", params=params)
    print(f"\nWith date range:")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")

def test_match_distribution():
    """Test GET /api/analytics/matches/distribution endpoint"""
    print("\n=== Testing GET /api/analytics/matches/distribution ===")
    
    # Test with default parameters
    response = requests.get(f"{BASE_URL}/matches/distribution")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    
    # Test with custom bucket size
    params = {
        'bucket_size': 20
    }
    response = requests.get(f"{BASE_URL}/matches/distribution", params=params)
    print(f"\nWith bucket_size=20:")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")

def test_error_handling():
    """Test error handling"""
    print("\n=== Testing Error Handling ===")
    
    # Test invalid limit
    response = requests.get(f"{BASE_URL}/skills/top", params={'limit': 200})
    print(f"Invalid limit - Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    
    # Test invalid source
    response = requests.get(f"{BASE_URL}/skills/top", params={'source': 'invalid'})
    print(f"\nInvalid source - Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    
    # Test invalid date format
    response = requests.get(f"{BASE_URL}/skills/top", params={'start_date': 'invalid-date'})
    print(f"\nInvalid date - Status Code: {response.status_code}")
    print(f"Response: {response.json()}")

if __name__ == '__main__':
    print("Starting Analytics Endpoints Tests")
    print("=" * 50)
    print("Note: Make sure the Flask server is running on http://localhost:5000")
    print("=" * 50)
    
    try:
        # Test all endpoints
        test_top_skills()
        test_skill_trends()
        test_candidate_stats()
        test_match_distribution()
        test_error_handling()
        
        print("\n" + "=" * 50)
        print("All tests completed!")
        print("=" * 50)
        
    except requests.exceptions.ConnectionError:
        print("\nERROR: Could not connect to the server.")
        print("Please make sure the Flask server is running:")
        print("  cd backend && python app.py")
        sys.exit(1)
    except Exception as e:
        print(f"\nERROR: {str(e)}")
        sys.exit(1)
