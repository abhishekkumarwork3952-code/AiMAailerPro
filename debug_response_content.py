#!/usr/bin/env python3
"""
Script to show the exact response content during login
"""

import requests
import re

def debug_response_content():
    """Show the exact response content during login"""
    
    base_url = "http://16.170.250.233"
    
    print("🔍 Debugging Response Content During Login")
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
        
        # Try to login
        print("\n🔑 Attempting login with test/123456...")
        login_data = {
            'username': 'test',
            'password': '123456',
            'csrfmiddlewaretoken': csrf_token
        }
        
        response = session.post(base_url, data=login_data, timeout=10)
        print(f"Login response status: {response.status_code}")
        print(f"Final URL: {response.url}")
        
        # Show the response content
        print(f"\n📄 Response Content Analysis:")
        print("=" * 60)
        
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
            'user created': 'user created' in content,
            'msg': 'msg' in content,
            'error': 'error' in content
        }
        
        print("Content indicators:")
        for indicator, found in indicators.items():
            status = "✅" if found else "❌"
            print(f"  {status} {indicator}: {found}")
        
        # Look for Django messages
        print(f"\n🔍 Django Messages Found:")
        django_messages = re.findall(r'<div[^>]*class="[^"]*msg[^"]*"[^>]*>([^<]+)</div>', response.text)
        if django_messages:
            for msg in django_messages:
                print(f"  📝 Message: {msg.strip()}")
        else:
            print("  ❌ No Django messages found")
        
        # Look for any text that might indicate success/failure
        print(f"\n🔍 Key Text Found:")
        if 'invalid username or password' in content:
            print("  ❌ Found: 'invalid username or password'")
        if 'user created' in content:
            print("  ✅ Found: 'user created'")
        if 'success' in content:
            print("  ✅ Found: 'success'")
        if 'welcome' in content:
            print("  ✅ Found: 'welcome'")
        
        # Show first 500 characters of response
        print(f"\n📄 Response Preview (first 500 chars):")
        print("-" * 60)
        preview = response.text[:500].replace('\n', '\n  ')
        print(f"  {preview}")
        if len(response.text) > 500:
            print("  ... (truncated)")
        
    except Exception as e:
        print(f"💥 Error: {str(e)}")

if __name__ == "__main__":
    debug_response_content()
