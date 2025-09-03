#!/usr/bin/env python3
"""
Test AWS Panel Connection - Real Panel Users Only
"""

import requests
import json

def test_aws_panel():
    base_url = "http://16.170.248.240:8000"
    
    print("🔍 Testing AWS Panel Connection...")
    print("=" * 60)
    print(f"Server: {base_url}")
    print("=" * 60)
    
    # Test 1: Check if server is online
    print("1. Testing server connectivity...")
    try:
        response = requests.get(f"{base_url}/", timeout=5)
        print(f"✅ Server responds (Status: {response.status_code})")
        if response.status_code == 404:
            print("⚠️ Server is online but endpoint not found - this is normal")
    except Exception as e:
        print(f"❌ Cannot connect to server: {e}")
        return
    
    # Test 2: Test different login endpoints
    endpoints = [
        "/users/login/",
        "/api/login/", 
        "/login/",
        "/auth/login/",
        "/admin/login/"
    ]
    
    print("\n2. Testing login endpoints...")
    working_endpoints = []
    
    for endpoint in endpoints:
        try:
            print(f"   Testing: {endpoint}")
            response = requests.post(f"{base_url}{endpoint}", 
                                   json={'username': 'test', 'password': 'test'},
                                   timeout=5)
            print(f"   Status: {response.status_code}")
            
            if response.status_code in [200, 401, 403]:
                working_endpoints.append(endpoint)
                print(f"   ✅ Endpoint works!")
            elif response.status_code == 404:
                print(f"   ❌ Endpoint not found")
            else:
                print(f"   ⚠️ Unexpected status: {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    print(f"\n✅ Working endpoints: {working_endpoints}")
    
    # Test 3: Test with your credentials
    print("\n3. Testing with your credentials...")
    print("Enter your AWS panel credentials:")
    
    username = input("Username: ").strip()
    password = input("Password: ").strip()
    
    if not username or not password:
        print("❌ No credentials provided")
        return
    
    print(f"\nTesting login for user: {username}")
    
    # Try different request formats
    request_formats = [
        {"username": username, "password": password},
        {"user": username, "pass": password},
        {"user_id": username, "password": password},
        {"email": username, "password": password},
        {"login": username, "password": password}
    ]
    
    for endpoint in working_endpoints:
        print(f"\n   Trying endpoint: {endpoint}")
        
        for i, data_format in enumerate(request_formats, 1):
            try:
                print(f"      Format {i}: {data_format}")
                response = requests.post(f"{base_url}{endpoint}", 
                                       json=data_format,
                                       timeout=5)
                
                print(f"      Status: {response.status_code}")
                
                if response.status_code == 200:
                    data = response.json()
                    print(f"      ✅ LOGIN SUCCESSFUL!")
                    print(f"      Response: {json.dumps(data, indent=2)}")
                    return True
                elif response.status_code == 401:
                    print(f"      ❌ Invalid credentials")
                elif response.status_code == 403:
                    print(f"      ❌ Access denied")
                else:
                    print(f"      Response: {response.text[:100]}...")
                    
            except Exception as e:
                print(f"      ❌ Error: {e}")
    
    print("\n❌ Login failed on all endpoints and formats")
    return False

if __name__ == "__main__":
    test_aws_panel()
