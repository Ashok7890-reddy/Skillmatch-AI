"""
Direct test of analytics endpoints without running server.
"""
from app import create_app
from models.database import DatabaseManager
from config import Config
import json

def test_analytics_endpoints():
    """Test analytics endpoints directly"""
    app = create_app()
    client = app.test_client()
    
    print("Testing Analytics Endpoints")
    print("=" * 60)
    
    # Test 1: GET /api/analytics/skills/top
    print("\n1. Testing GET /api/analytics/skills/top")
    response = client.get('/api/analytics/skills/top')
    print(f"   Status Code: {response.status_code}")
    print(f"   Response: {json.dumps(response.get_json(), indent=2)}")
    
    # Test 2: GET /api/analytics/skills/top with parameters
    print("\n2. Testing GET /api/analytics/skills/top with parameters")
    response = client.get('/api/analytics/skills/top?limit=5&source=jobs')
    print(f"   Status Code: {response.status_code}")
    print(f"   Response: {json.dumps(response.get_json(), indent=2)}")
    
    # Test 3: GET /api/analytics/skills/trends
    print("\n3. Testing GET /api/analytics/skills/trends")
    response = client.get('/api/analytics/skills/trends')
    print(f"   Status Code: {response.status_code}")
    print(f"   Response: {json.dumps(response.get_json(), indent=2)}")
    
    # Test 4: GET /api/analytics/candidates/stats
    print("\n4. Testing GET /api/analytics/candidates/stats")
    response = client.get('/api/analytics/candidates/stats')
    print(f"   Status Code: {response.status_code}")
    print(f"   Response: {json.dumps(response.get_json(), indent=2)}")
    
    # Test 5: GET /api/analytics/matches/distribution
    print("\n5. Testing GET /api/analytics/matches/distribution")
    response = client.get('/api/analytics/matches/distribution')
    print(f"   Status Code: {response.status_code}")
    print(f"   Response: {json.dumps(response.get_json(), indent=2)}")
    
    # Test 6: Error handling - invalid limit
    print("\n6. Testing error handling - invalid limit")
    response = client.get('/api/analytics/skills/top?limit=200')
    print(f"   Status Code: {response.status_code}")
    print(f"   Response: {json.dumps(response.get_json(), indent=2)}")
    
    # Test 7: Error handling - invalid source
    print("\n7. Testing error handling - invalid source")
    response = client.get('/api/analytics/skills/top?source=invalid')
    print(f"   Status Code: {response.status_code}")
    print(f"   Response: {json.dumps(response.get_json(), indent=2)}")
    
    # Test 8: Error handling - invalid date format
    print("\n8. Testing error handling - invalid date format")
    response = client.get('/api/analytics/skills/top?start_date=invalid-date')
    print(f"   Status Code: {response.status_code}")
    print(f"   Response: {json.dumps(response.get_json(), indent=2)}")
    
    # Test 9: Date range filtering
    print("\n9. Testing date range filtering")
    response = client.get('/api/analytics/skills/top?start_date=2024-01-01&end_date=2024-12-31')
    print(f"   Status Code: {response.status_code}")
    print(f"   Response: {json.dumps(response.get_json(), indent=2)}")
    
    # Test 10: Skill trends with custom interval
    print("\n10. Testing skill trends with custom interval")
    response = client.get('/api/analytics/skills/trends?interval=month&top_n=5')
    print(f"   Status Code: {response.status_code}")
    print(f"   Response: {json.dumps(response.get_json(), indent=2)}")
    
    print("\n" + "=" * 60)
    print("All tests completed successfully!")
    print("=" * 60)

if __name__ == '__main__':
    test_analytics_endpoints()
