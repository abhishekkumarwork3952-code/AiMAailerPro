#!/usr/bin/env python3
"""
Find the correct login endpoint for AWS Panel
"""

import requests
import json

def find_login_endpoint():
    base_url = "http://16.170.248.240:8000"
    
    print("🔍 Finding correct login endpoint...")
    print("=" * 60)
    print(f"Server: {base_url}")
    print("=" * 60)
    
    # Test 1: Check dashboard
    print("1. Checking dashboard...")
    try:
        response = requests.get(f"{base_url}/dashboard/", timeout=5)
        print(f"Dashboard Status: {response.status_code}")
        if response.status_code == 200:
            print("✅ Dashboard accessible")
        else:
            print(f"Dashboard response: {response.text[:200]}...")
    except Exception as e:
        print(f"❌ Dashboard error: {e}")
    
    # Test 2: Check if login is form-based
    print("\n2. Checking for form-based login...")
    try:
        response = requests.get(f"{base_url}/login", timeout=5)
        print(f"Login page Status: {response.status_code}")
        if response.status_code == 200:
            print("✅ Login page found")
            print("This might be a web form, not API")
    except Exception as e:
        print(f"❌ Login page error: {e}")
    
    # Test 3: Try different API endpoints
    print("\n3. Testing API endpoints...")
    api_endpoints = [
        "/api/auth/login",
        "/api/user/login", 
        "/api/login",
        "/auth/login",
        "/user/login",
        "/login",
        "/admin/login",
        "/dashboard/login",
        "/api/dashboard/login"
    ]
    
    for endpoint in api_endpoints:
        try:
            print(f"   Testing: {endpoint}")
            response = requests.post(f"{base_url}{endpoint}", 
                                   json={'username': 'test', 'password': 'test'},
                                   timeout=3)
            print(f"   Status: {response.status_code}")
            
            if response.status_code in [200, 401, 403]:
                print(f"   ✅ Endpoint responds!")
            elif response.status_code == 404:
                print(f"   ❌ Not found")
            else:
                print(f"   ⚠️ Status: {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    # Test 4: Try GET request to login
    print("\n4. Testing GET login endpoints...")
    get_endpoints = [
        "/login",
        "/admin/login", 
        "/dashboard/login"
    ]
    
    for endpoint in get_endpoints:
        try:
            print(f"   Testing GET: {endpoint}")
            response = requests.get(f"{base_url}{endpoint}", timeout=3)
            print(f"   Status: {response.status_code}")
            
            if response.status_code == 200:
                print(f"   ✅ GET endpoint works!")
            elif response.status_code == 404:
                print(f"   ❌ Not found")
            else:
                print(f"   ⚠️ Status: {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    print("\n" + "=" * 60)
    print("🔧 Recommendations:")
    print("1. Check if login is web-based (not API)")
    print("2. Try accessing: http://16.170.248.240:8000/login")
    print("3. Check panel documentation for API endpoints")
    print("4. Contact panel admin for correct API format")

if __name__ == "__main__":
    find_login_endpoint()
