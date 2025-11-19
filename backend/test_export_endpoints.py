"""
Test script for export endpoints.
This script tests the export API endpoints to ensure they work correctly.

Note: This requires the Flask app to be running on localhost:5000
and requires existing match results in the database.
"""
import sys
import requests
from datetime import datetime, timedelta
import os

# Base URL for the API
BASE_URL = "http://localhost:5000/api/export"

def test_export_matches_pdf():
    """Test POST /api/export/matches/pdf endpoint"""
    print("\n=== Testing POST /api/export/matches/pdf ===")
    
    # You need to replace this with an actual job_id from your database
    test_job_id = "test-job-1"
    
    # Test basic PDF export
    payload = {
        "job_id": test_job_id,
        "include_job_info": True
    }
    
    print(f"Requesting PDF export for job: {test_job_id}")
    response = requests.post(f"{BASE_URL}/matches/pdf", json=payload)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        # Save the PDF file
        filename = f"test_match_results_{test_job_id}.pdf"
        with open(filename, 'wb') as f:
            f.write(response.content)
        print(f"✓ PDF saved successfully: {filename}")
        print(f"  File size: {len(response.content)} bytes")
        print(f"  Content-Type: {response.headers.get('Content-Type')}")
    else:
        print(f"✗ Error: {response.json()}")
    
    # Test with filters
    print("\n--- Testing with filters ---")
    payload = {
        "job_id": test_job_id,
        "limit": 10,
        "min_score": 60.0,
        "title": "Top 10 Candidates Report"
    }
    
    response = requests.post(f"{BASE_URL}/matches/pdf", json=payload)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        filename = f"test_match_results_filtered.pdf"
        with open(filename, 'wb') as f:
            f.write(response.content)
        print(f"✓ Filtered PDF saved: {filename}")
    else:
        print(f"✗ Error: {response.json()}")
    
    # Test error case - missing job_id
    print("\n--- Testing error case (missing job_id) ---")
    response = requests.post(f"{BASE_URL}/matches/pdf", json={})
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")


def test_export_matches_csv():
    """Test POST /api/export/matches/csv endpoint"""
    print("\n=== Testing POST /api/export/matches/csv ===")
    
    # You need to replace this with an actual job_id from your database
    test_job_id = "test-job-1"
    
    # Test basic CSV export
    payload = {
        "job_id": test_job_id,
        "include_skills": True
    }
    
    print(f"Requesting CSV export for job: {test_job_id}")
    response = requests.post(f"{BASE_URL}/matches/csv", json=payload)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        # Save the CSV file
        filename = f"test_match_results_{test_job_id}.csv"
        with open(filename, 'wb') as f:
            f.write(response.content)
        print(f"✓ CSV saved successfully: {filename}")
        print(f"  File size: {len(response.content)} bytes")
        print(f"  Content-Type: {response.headers.get('Content-Type')}")
        
        # Show first few lines
        print("\n  First few lines of CSV:")
        lines = response.content.decode('utf-8').split('\n')[:5]
        for line in lines:
            print(f"    {line}")
    else:
        print(f"✗ Error: {response.json()}")
    
    # Test without skills
    print("\n--- Testing without skills ---")
    payload = {
        "job_id": test_job_id,
        "include_skills": False,
        "limit": 20
    }
    
    response = requests.post(f"{BASE_URL}/matches/csv", json=payload)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        filename = f"test_match_results_no_skills.csv"
        with open(filename, 'wb') as f:
            f.write(response.content)
        print(f"✓ CSV without skills saved: {filename}")
    else:
        print(f"✗ Error: {response.json()}")


def test_export_analytics_pdf():
    """Test POST /api/export/analytics/pdf endpoint"""
    print("\n=== Testing POST /api/export/analytics/pdf ===")
    
    # Test basic analytics export
    payload = {
        "include_top_skills": True,
        "include_candidate_stats": True,
        "include_match_distribution": True,
        "title": "Test Analytics Report"
    }
    
    print("Requesting analytics PDF export")
    response = requests.post(f"{BASE_URL}/analytics/pdf", json=payload)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        # Save the PDF file
        filename = "test_analytics_report.pdf"
        with open(filename, 'wb') as f:
            f.write(response.content)
        print(f"✓ Analytics PDF saved successfully: {filename}")
        print(f"  File size: {len(response.content)} bytes")
        print(f"  Content-Type: {response.headers.get('Content-Type')}")
    else:
        print(f"✗ Error: {response.json()}")
    
    # Test with date range
    print("\n--- Testing with date range ---")
    end_date = datetime.now()
    start_date = end_date - timedelta(days=90)
    
    payload = {
        "include_top_skills": True,
        "include_candidate_stats": True,
        "start_date": start_date.strftime('%Y-%m-%d'),
        "end_date": end_date.strftime('%Y-%m-%d'),
        "top_skills_limit": 15,
        "title": "Q4 2025 Analytics Report"
    }
    
    response = requests.post(f"{BASE_URL}/analytics/pdf", json=payload)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        filename = "test_analytics_report_filtered.pdf"
        with open(filename, 'wb') as f:
            f.write(response.content)
        print(f"✓ Filtered analytics PDF saved: {filename}")
    else:
        print(f"✗ Error: {response.json()}")
    
    # Test with only top skills
    print("\n--- Testing with only top skills ---")
    payload = {
        "include_top_skills": True,
        "include_candidate_stats": False,
        "include_match_distribution": False,
        "top_skills_limit": 30
    }
    
    response = requests.post(f"{BASE_URL}/analytics/pdf", json=payload)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        filename = "test_analytics_skills_only.pdf"
        with open(filename, 'wb') as f:
            f.write(response.content)
        print(f"✓ Skills-only PDF saved: {filename}")
    else:
        print(f"✗ Error: {response.json()}")


def test_error_cases():
    """Test various error cases"""
    print("\n=== Testing Error Cases ===")
    
    # Test invalid date format
    print("\n--- Testing invalid date format ---")
    payload = {
        "start_date": "invalid-date",
        "include_top_skills": True
    }
    response = requests.post(f"{BASE_URL}/analytics/pdf", json=payload)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    
    # Test non-existent job
    print("\n--- Testing non-existent job ---")
    payload = {
        "job_id": "non-existent-job-id-12345"
    }
    response = requests.post(f"{BASE_URL}/matches/pdf", json=payload)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")


def main():
    """Run all tests"""
    print("=" * 60)
    print("Export Endpoints Test Suite")
    print("=" * 60)
    print("\nNote: Make sure the Flask app is running on localhost:5000")
    print("and that you have match results in the database.")
    print("\nYou may need to update test_job_id in the test functions")
    print("to match an actual job ID from your database.")
    print("=" * 60)
    
    try:
        # Check if server is running
        response = requests.get("http://localhost:5000/health", timeout=2)
        if response.status_code != 200:
            print("\n✗ Server is not responding correctly")
            return
        print("\n✓ Server is running")
    except requests.exceptions.RequestException:
        print("\n✗ Cannot connect to server at localhost:5000")
        print("Please start the Flask app first: python app.py")
        return
    
    # Run tests
    test_export_matches_pdf()
    test_export_matches_csv()
    test_export_analytics_pdf()
    test_error_cases()
    
    print("\n" + "=" * 60)
    print("Test suite completed!")
    print("=" * 60)
    print("\nGenerated files:")
    for filename in os.listdir('.'):
        if filename.startswith('test_') and (filename.endswith('.pdf') or filename.endswith('.csv')):
            size = os.path.getsize(filename)
            print(f"  - {filename} ({size} bytes)")


if __name__ == "__main__":
    main()
