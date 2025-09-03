#!/usr/bin/env python3
"""
Final debug script to test login with correct field names
"""

import requests
import re

def debug_login_final():
    """Test login with correct field names"""
    
    base_url = "http://16.170.250.233"
    
    print("🔍 Final Login Debug - Testing with Correct Field Names")
    print("=" * 60)
    print(f"Panel URL: {base_url}")
    print()
    
    try:
        session = requests.Session()
        
        # Get login page
        print("📋 Getting login page...")
        response = session.get(f"{base_url}/login/", timeout=10)
        if response.status_code != 200:
            print("❌ Cannot access login page!")
            return
        
        print(f"✅ Login page accessed: {response.status_code}")
        
        # Extract CSRF token
        csrf_match = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', response.text)
        if not csrf_match:
            print("❌ No CSRF token found!")
            return
        
        csrf_token = csrf_match.group(1)
        print(f"✅ CSRF token: {csrf_token[:20]}...")
        
        # Try to login with correct field names
        print("\n🔑 Attempting login with Abhishekk/Abhishekkk...")
        login_data = {
            'username': 'Abhishekk',  # Using 'username' field as per login form
            'password': 'Abhishekkk',
            'csrfmiddlewaretoken': csrf_token
        }
        
        print(f"📤 Sending login data: {login_data}")
        
        response = session.post(f"{base_url}/login/", data=login_data, timeout=10)
        print(f"Login response status: {response.status_code}")
        print(f"Final URL: {response.url}")
        
        # Check response headers
        print(f"\n📋 Response Headers:")
        for key, value in response.headers.items():
            if key.lower() in ['location', 'set-cookie', 'content-type']:
                print(f"  {key}: {value}")
        
        # Check if we got redirected
        if response.history:
            print(f"\n🔄 Redirect History:")
            for r in response.history:
                print(f"  {r.status_code} -> {r.url}")
        
        # Show response content analysis
        print(f"\n📄 Response Content Analysis:")
        content = response.text.lower()
        
        # Check for various indicators
        indicators = {
            'login': 'login' in content,
            'username': 'username' in content,
            'password': 'password' in content,
            'invalid': 'invalid' in content,
            'incorrect': 'incorrect' in content,
            'success': 'success' in content,
            'welcome': 'welcome' in content,
            'dashboard': 'dashboard' in content,
            'logout': 'logout' in content,
            'user list': 'user list' in content,
            'internet art tools': 'internet art tools' in content
        }
        
        print("Content indicators:")
        for indicator, found in indicators.items():
            status = "✅" if found else "❌"
            print(f"  {status} {indicator}: {found}")
        
        # Check if we're on dashboard page
        if 'user list' in content or 'internet art tools' in content:
            print("\n🎉 SUCCESS! We're on the dashboard page!")
            print("Login should work in AI Mailer Pro!")
        else:
            print("\n❌ Still on login page or error page")
            print("Login failed - need to investigate further")
        
        # Show first 300 characters of response
        print(f"\n📄 Response Preview (first 300 chars):")
        print("-" * 60)
        preview = response.text[:300].replace('\n', '\n  ')
        print(f"  {preview}")
        if len(response.text) > 300:
            print("  ... (truncated)")
        
    except Exception as e:
        print(f"💥 Error: {str(e)}")

if __name__ == "__main__":
    debug_login_final()
