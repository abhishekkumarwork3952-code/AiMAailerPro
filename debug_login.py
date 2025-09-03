#!/usr/bin/env python3
"""
Debug script to test AWS panel login
"""

import requests
import re

def debug_aws_login():
    """Debug the AWS panel login process"""
    
    base_url = "http://16.170.250.233"
    username = "Abhishek"  # Change this to test different users
    password = "198"  # Change this to test different passwords
    
    print("🔍 AWS Panel Login Debug")
    print("=" * 50)
    print(f"Panel URL: {base_url}")
    print(f"Username: {username}")
    print(f"Password: {password}")
    print()
    
    try:
        # Create session
        session = requests.Session()
        
        # Step 1: Get login page
        print("📋 Step 1: Getting login page...")
        response = session.get(f"{base_url}/login/", timeout=10)
        print(f"   Status: {response.status_code}")
        print(f"   URL: {response.url}")
        print(f"   Content length: {len(response.text)} characters")
        
        if response.status_code != 200:
            print("   ❌ Cannot access login page!")
            return
        
        # Step 2: Extract CSRF token
        print("\n🔑 Step 2: Extracting CSRF token...")
        csrf_match = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', response.text)
        
        if not csrf_match:
            print("   ❌ No CSRF token found!")
            print("   Page content preview:")
            print("   " + response.text[:300] + "...")
            return
        
        csrf_token = csrf_match.group(1)
        print(f"   ✅ CSRF token: {csrf_token[:20]}...")
        
        # Step 3: Submit login
        print("\n📤 Step 3: Submitting login data...")
        login_data = {
            'username': username,
            'password': password,
            'csrfmiddlewaretoken': csrf_token
        }
        
        response = session.post(f"{base_url}/login/", data=login_data, timeout=10)
        print(f"   Status: {response.status_code}")
        print(f"   Final URL: {response.url}")
        print(f"   Response length: {len(response.text)} characters")
        
        # Step 4: Analyze response
        print("\n🔍 Step 4: Analyzing response...")
        
        if response.status_code == 200:
            content = response.text.lower()
            
            # Check for common indicators
            indicators = {
                'login': 'login' in content,
                'username': 'username' in content,
                'password': 'password' in content,
                'dashboard': 'dashboard' in content,
                'welcome': 'welcome' in content,
                'logout': 'logout' in content,
                'error': 'error' in content,
                'invalid': 'invalid' in content,
                'incorrect': 'incorrect' in content,
                'success': 'success' in content
            }
            
            print("   Content analysis:")
            for indicator, found in indicators.items():
                status = "✅" if found else "❌"
                print(f"     {status} {indicator}: {found}")
            
            # Check for Django messages
            django_messages = re.findall(r'class="[^"]*alert[^"]*"[^>]*>([^<]+)', response.text)
            if django_messages:
                print(f"\n   🚨 Django messages found:")
                for msg in django_messages:
                    print(f"     - {msg.strip()}")
            
            # Check for form errors
            form_errors = re.findall(r'<li[^>]*>([^<]+)</li>', response.text)
            if form_errors:
                print(f"\n   ⚠️  Form errors found:")
                for error in form_errors:
                    if any(keyword in error.lower() for keyword in ['error', 'invalid', 'required']):
                        print(f"     - {error.strip()}")
            
            # Show response preview
            print(f"\n   📄 Response preview (first 500 chars):")
            print("   " + "-" * 50)
            preview = response.text[:500].replace('\n', '\n   ')
            print(f"   {preview}")
            if len(response.text) > 500:
                print("   ... (truncated)")
            
            # Determine login status
            print(f"\n🎯 Login Status Analysis:")
            if response.url != f"{base_url}/login/":
                print("   ✅ SUCCESS: Redirected away from login page")
            elif 'dashboard' in content or 'welcome' in content or 'logout' in content:
                print("   ✅ SUCCESS: Found success indicators in content")
            elif 'error' in content or 'invalid' in content or 'incorrect' in content:
                print("   ❌ FAILED: Found error indicators in content")
            else:
                print("   ❓ UNCLEAR: No clear success or failure indicators")
                
        else:
            print(f"   ❌ Login request failed with status: {response.status_code}")
            
    except Exception as e:
        print(f"   💥 Error: {str(e)}")

if __name__ == "__main__":
    debug_aws_login()
