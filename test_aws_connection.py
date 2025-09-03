#!/usr/bin/env python3
"""
Test AWS Panel Connection
"""

import requests
import json

def test_aws_connection():
    base_url = "http://16.170.248.240:8000"
    
    print("🔍 Testing AWS Panel Connection...")
    print("=" * 50)
    
    # Test 1: Check if server is online
    print("1. Testing server connectivity...")
    try:
        response = requests.get(f"{base_url}/users/dashboard/", timeout=5)
        if response.status_code == 200:
            print("✅ Server is online")
        else:
            print(f"⚠️ Server responded with status: {response.status_code}")
    except Exception as e:
        print(f"❌ Cannot connect to server: {e}")
        return
    
    # Test 2: Test login endpoint
    print("\n2. Testing login endpoint...")
    try:
        response = requests.post(f"{base_url}/users/login/", 
                               json={'username': 'test', 'password': 'test'},
                               timeout=5)
        print(f"✅ Login endpoint responds (Status: {response.status_code})")
        if response.status_code != 200:
            print(f"Response: {response.text[:100]}...")
    except Exception as e:
        print(f"❌ Login endpoint error: {e}")
    
    # Test 3: Test with invalid credentials
    print("\n3. Testing with invalid credentials...")
    try:
        response = requests.post(f"{base_url}/users/login/", 
                               json={'username': 'invalid', 'password': 'invalid'},
                               timeout=5)
        print(f"Status: {response.status_code}")
        if response.status_code == 401:
            print("✅ Properly rejects invalid credentials")
        else:
            print(f"Response: {response.text[:100]}...")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print("\n" + "=" * 50)
    print("🔧 To use the tool:")
    print("1. Make sure your AWS panel has users")
    print("2. Use valid username/password from your panel")
    print("3. Run: python login.py")

if __name__ == "__main__":
    test_aws_connection()
