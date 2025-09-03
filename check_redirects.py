#!/usr/bin/env python3
"""
Script to check Django redirects after login
"""

import requests
import re

def check_redirects():
    """Check if Django redirects after login"""
    
    base_url = "http://16.170.250.233"
    
    print("🔍 Checking Django Redirects After Login")
    print("=" * 60)
    print(f"Panel URL: {base_url}")
    print()
    
    try:
        session = requests.Session()
        
        # Get login page
        print("📋 Getting login page...")
        response = session.get(base_url, timeout=10)
        if response.status_code != 200:
            print("❌ Cannot access login page!")
            return
        
        # Extract CSRF token
        csrf_match = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', response.text)
        if not csrf_match:
            print("❌ No CSRF token found!")
            return
        
        csrf_token = csrf_match.group(1)
        print(f"✅ CSRF token: {csrf_match.group(1)[:20]}...")
        
        # Try to login with allow_redirects=False to see what happens
        print("\n🔑 Attempting login with test/123456 (no redirects)...")
        login_data = {
            'username': 'test',
            'password': '123456',
            'csrfmiddlewaretoken': csrf_token
        }
        
        response = session.post(base_url, data=login_data, timeout=10, allow_redirects=False)
        print(f"Login response status: {response.status_code}")
        print(f"Response URL: {response.url}")
        
        # Check for redirect headers
        if 'Location' in response.headers:
            print(f"🔄 Redirect Location: {response.headers['Location']}")
        
        # Check response history
        print(f"\n📋 Response History:")
        if response.history:
            for r in response.history:
                print(f"  {r.status_code} -> {r.url}")
        else:
            print("  No redirects in history")
        
        # Now try with redirects enabled
        print(f"\n🔑 Attempting login with redirects enabled...")
        response = session.post(base_url, data=login_data, timeout=10, allow_redirects=True)
        print(f"Final response status: {response.status_code}")
        print(f"Final URL: {response.url}")
        
        # Check if we ended up somewhere different
        if response.url != base_url and response.url != f"{base_url}/login/":
            print(f"✅ Successfully redirected to: {response.url}")
            
            # Check the content of the final page
            content = response.text.lower()
            if 'dashboard' in content or 'welcome' in content or 'logout' in content:
                print("✅ Found dashboard/welcome content - login successful!")
            else:
                print("❓ Redirected but unclear content")
        else:
            print("❌ Still on login page - login failed")
        
        # Check cookies and session
        print(f"\n🍪 Session Cookies:")
        for cookie in session.cookies:
            print(f"  {cookie.name}: {cookie.value}")
        
    except Exception as e:
        print(f"💥 Error: {str(e)}")

if __name__ == "__main__":
    check_redirects()
