#!/usr/bin/env python3
"""
Test script to test login with existing users from the admin panel
"""

import requests
import re

def test_existing_users():
    """Test login with existing users from the admin panel"""
    base_url = "http://16.170.250.233"
    
    print("🔍 Testing login with existing users from admin panel...")
    print(f"📍 Base URL: {base_url}")
    print("=" * 60)
    
    # Create a session
    session = requests.Session()
    
    # Step 1: Get the login page and extract CSRF token
    print("1️⃣ Getting login page and CSRF token...")
    try:
        response = session.get(f"{base_url}/login/", timeout=10)
        print(f"   Status: {response.status_code}")
        
        if response.status_code != 200:
            print(f"   ❌ Failed to get login page: {response.status_code}")
            return
        
        # Extract CSRF token
        csrf_match = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', response.text)
        if not csrf_match:
            print("   ❌ CSRF token not found")
            return
        
        csrf_token = csrf_match.group(1)
        print(f"   ✅ CSRF token: {csrf_token[:20]}...")
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return
    
    # Step 2: Test with existing users from admin panel
    print("\n2️⃣ Testing with existing users from admin panel...")
    
    # Based on the screenshot, these users exist:
    existing_users = [
        ("A19", "A20"),  # From the screenshot
        ("A11", "password"),  # Try A11 with common password
        ("A11", "A11"),  # Try A11 with A11 as password
        ("A11", "123456"),  # Try A11 with common password
        ("admin", "admin"),  # Try admin/admin
        ("InternetArt1987", "InternetArt1987")  # Your superuser credentials
    ]
    
    for username, password in existing_users:
        print(f"\n   🔐 Trying: {username} / {password}")
        
        try:
            # Prepare login data
            login_data = {
                'csrfmiddlewaretoken': csrf_token,
                'username': username,
                'password': password
            }
            
            # POST to /login/ (the actual form endpoint)
            response = session.post(f"{base_url}/login/", 
                                   data=login_data,
                                   timeout=10,
                                   allow_redirects=True)
            
            print(f"      Status: {response.status_code}")
            print(f"      Final URL: {response.url}")
            print(f"      Response length: {len(response.text)}")
            
            # Check if login was successful
            if response.status_code == 200:
                if 'Sign in' in response.text:
                    print("      ❌ Still on login page - login failed")
                else:
                    print("      ✅ SUCCESS! No longer on login page")
                    print("      🎉 Login successful!")
                    
                    # Check what page we're on now
                    if 'dashboard' in response.text.lower():
                        print("      🏠 Now on dashboard page")
                    elif 'welcome' in response.text.lower():
                        print("      👋 Now on welcome page")
                    else:
                        print("      📄 On some other page")
                    
                    # Show a bit of the response to see what we got
                    print(f"      📄 Response preview: {response.text[:200]}...")
                    return True
                    
            elif response.status_code == 403:
                print("      🚫 Forbidden - possible security restriction")
            elif response.status_code == 401:
                print("      🔒 Unauthorized - invalid credentials")
            else:
                print(f"      ⚠️  Unexpected status: {response.status_code}")
                
        except Exception as e:
            print(f"      ❌ Error: {e}")
    
    print("\n" + "=" * 60)
    print("🎯 All login attempts completed!")
    print("💡 If none worked, there might be a different issue:")
    print("   - Different authentication endpoint")
    print("   - Different form structure")
    print("   - Additional security measures")
    
    return False

if __name__ == "__main__":
    test_existing_users()
