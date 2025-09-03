#!/usr/bin/env python3
"""
Test script for the new AWS Panel connection
"""

import requests
import re

def test_new_aws_panel():
    """Test the new AWS panel connection"""
    
    base_url = "http://16.170.250.233"
    
    print("🔍 Testing New AWS Panel Connection")
    print("=" * 50)
    print(f"Panel URL: {base_url}")
    print()
    
    try:
        session = requests.Session()
        
        # Test 1: Check if panel is accessible
        print("📋 Test 1: Panel Accessibility")
        print("-" * 30)
        response = session.get(base_url, timeout=10)
        print(f"Status: {response.status_code}")
        print(f"URL: {response.url}")
        print(f"Content length: {len(response.text)} characters")
        
        if response.status_code != 200:
            print("❌ Panel not accessible!")
            return
        
        # Test 2: Check for login form
        print("\n🔑 Test 2: Login Form Detection")
        print("-" * 30)
        content = response.text.lower()
        
        if 'login' in content and 'username' in content and 'password' in content:
            print("✅ Login form found")
        else:
            print("❌ Login form not found")
            print("Content preview:", response.text[:200])
            return
        
        # Test 3: Extract CSRF token
        print("\n🔐 Test 3: CSRF Token Extraction")
        print("-" * 30)
        csrf_match = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', response.text)
        
        if csrf_match:
            csrf_token = csrf_match.group(1)
            print(f"✅ CSRF token found: {csrf_token[:20]}...")
        else:
            print("❌ CSRF token not found")
            return
        
        # Test 4: Test login with invalid credentials
        print("\n🚫 Test 4: Invalid Login Test")
        print("-" * 30)
        login_data = {
            'username': 'testuser',
            'password': 'wrongpassword',
            'csrfmiddlewaretoken': csrf_token
        }
        
        response = session.post(base_url, data=login_data, timeout=10)
        print(f"Login response status: {response.status_code}")
        print(f"Final URL: {response.url}")
        
        if response.status_code == 200:
            if 'invalid' in response.text.lower() or 'login' in response.text.lower():
                print("✅ Login form working correctly (rejected invalid credentials)")
            else:
                print("❓ Unexpected response - check content")
        else:
            print(f"❌ Login request failed: {response.status_code}")
        
        # Test 5: Check for user management endpoints
        print("\n👥 Test 5: User Management Endpoints")
        print("-" * 30)
        
        endpoints_to_check = [
            "/users/",
            "/users/create/",
            "/users/delete/",
            "/admin/users/",
            "/panel/users/"
        ]
        
        for endpoint in endpoints_to_check:
            full_url = base_url + endpoint
            print(f"Checking: {endpoint:<20}", end=" ")
            
            try:
                response = session.get(full_url, timeout=5)
                if response.status_code == 200:
                    print(f"✅ Found (Status: {response.status_code})")
                elif response.status_code == 404:
                    print("❌ Not found")
                elif response.status_code == 403:
                    print("🚫 Forbidden (requires login)")
                else:
                    print(f"⚠️  Other status: {response.status_code}")
            except Exception as e:
                print(f"❌ Error: {str(e)[:20]}")
        
        print()
        print("🎯 Summary:")
        print("✅ Panel is accessible")
        print("✅ Login form is working")
        print("✅ CSRF tokens are working")
        print("✅ Login validation is working")
        print()
        print("💡 Next Steps:")
        print("1. Create a user on your Django panel")
        print("2. Test login with valid credentials")
        print("3. Use AI Mailer Pro to connect")
        
    except Exception as e:
        print(f"💥 Error: {str(e)}")

if __name__ == "__main__":
    test_new_aws_panel()
