#!/usr/bin/env python3
"""Test CORS configuration for FastAPI Tmux API"""

import requests
import sys
from typing import Optional

def test_cors(api_url: str = "http://localhost:8000", origin: Optional[str] = None):
    """Test CORS headers from the API"""
    
    # Test preflight request (OPTIONS)
    headers = {
        "Origin": origin or "https://example.com",
        "Access-Control-Request-Method": "GET",
        "Access-Control-Request-Headers": "Authorization,Content-Type"
    }
    
    print(f"Testing CORS with API URL: {api_url}")
    print(f"Testing origin: {headers['Origin']}")
    print("-" * 50)
    
    try:
        # Test OPTIONS request (preflight)
        print("\n1. Testing OPTIONS (preflight) request:")
        response = requests.options(f"{api_url}/session", headers=headers)
        print(f"   Status: {response.status_code}")
        print("   CORS Headers:")
        for header in ["Access-Control-Allow-Origin", "Access-Control-Allow-Methods", 
                      "Access-Control-Allow-Headers", "Access-Control-Allow-Credentials"]:
            value = response.headers.get(header, "Not present")
            print(f"   - {header}: {value}")
        
        # Test actual GET request
        print("\n2. Testing GET request with Origin header:")
        headers_get = {
            "Origin": origin or "https://example.com",
            "Authorization": "Bearer test-api-key-12345"  # Using the test API key from .env
        }
        response = requests.get(f"{api_url}/", headers=headers_get)
        print(f"   Status: {response.status_code}")
        print("   CORS Headers:")
        cors_origin = response.headers.get("Access-Control-Allow-Origin", "Not present")
        print(f"   - Access-Control-Allow-Origin: {cors_origin}")
        
        if response.status_code == 200:
            print(f"\n3. Response body: {response.json()}")
        else:
            print(f"\n3. Error response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("\nERROR: Cannot connect to the API. Make sure the container is running:")
        print("  docker-compose up -d")
    except Exception as e:
        print(f"\nERROR: {type(e).__name__}: {e}")

if __name__ == "__main__":
    # Allow custom API URL and origin from command line
    api_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
    origin = sys.argv[2] if len(sys.argv) > 2 else None
    
    test_cors(api_url, origin)