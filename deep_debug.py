#!/usr/bin/env python3
"""
Deep debug script to see exactly what Django is returning
"""

import requests
import re

def deep_debug_login():
    """Deep debug the login process"""
    
    base_url = "http://16.170.250.233"
    
    print("🔍 Deep Debug - Django Panel Login")
    print("=" * 60)
    print(f"Panel URL: {base_url}")
    print()
    
    try:
        session = requests.Session()
        
        # Step 1: Get login page
        print("📋 Step 1: Getting login page...")
        response = session.get(f"{base_url}/login/", timeout=10)
        print(f"Status: {response.status_code}")
        print(f"URL: {response.url}")
        print(f"Content length: {len(response.text)} characters")
        
        if response.status_code != 200:
            print("❌ Cannot access login page!")
            return
        
        # Step 2: Extract CSRF token
        csrf_match = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', response.text)
        if not csrf_match:
            print("❌ No CSRF token found!")
            print("Page content preview:")
            print(response.text[:500])
            return
        
        csrf_token = csrf_match.group(1)
        print(f"✅ CSRF token: {csrf_token[:20]}...")
        
        # Step 3: Try to login with a test user
        print("\n🔑 Step 2: Attempting login...")
        login_data = {
            'username': 'testuser',
            'password': 'testpass123',
            'csrfmiddlewaretoken': csrf_token
        }
        
        response = session.post(f"{base_url}/login/", data=login_data, timeout=10)
        print(f"Login response status: {response.status_code}")
        print(f"Final URL: {response.url}")
        print(f"Response length: {len(response.text)} characters")
        
        # Step 4: Analyze the response in detail
        print("\n🔍 Step 3: Analyzing response...")
        
        if response.status_code == 200:
            content = response.text.lower()
            
            # Check for specific Django messages
            django_messages = re.findall(r'<li[^>]*class="[^"]*error[^"]*"[^>]*>([^<]+)</li>', response.text)
            if django_messages:
                print(f"🚨 Django error messages found:")
                for msg in django_messages:
                    print(f"    - {msg.strip()}")
            
            # Check for form errors
            form_errors = re.findall(r'<span[^>]*class="[^"]*error[^"]*"[^>]*>([^<]+)</span>', response.text)
            if form_errors:
                print(f"⚠️  Form errors found:")
                for error in form_errors:
                    print(f"    - {error.strip()}")
            
            # Check for any error text
            error_patterns = [
                r'error[^<]*',
                r'invalid[^<]*',
                r'incorrect[^<]*',
                r'failed[^<]*',
                r'wrong[^<]*'
            ]
            
            found_errors = []
            for pattern in error_patterns:
                matches = re.findall(pattern, content)
                if matches:
                    found_errors.extend(matches[:3])  # Limit to first 3
            
            if found_errors:
                print(f"❌ Error indicators found:")
                for error in found_errors[:5]:
                    print(f"    - {error}")
            
            # Show the actual response content
            print(f"\n📄 Full Response Content:")
            print("=" * 60)
            print(response.text)
            print("=" * 60)
            
        else:
            print(f"❌ Login request failed with status: {response.status_code}")
            print(f"Response headers: {dict(response.headers)}")
        
        # Step 5: Check if there are any redirects
        print(f"\n🔄 Step 4: Checking redirects...")
        if response.history:
            print("Redirects found:")
            for r in response.history:
                print(f"    {r.status_code} -> {r.url}")
        
        # Step 6: Check cookies and session
        print(f"\n🍪 Step 5: Checking session...")
        print(f"Cookies: {dict(session.cookies)}")
        print(f"Session headers: {dict(session.headers)}")
        
    except Exception as e:
        print(f"💥 Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    deep_debug_login()
