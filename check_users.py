#!/usr/bin/env python3
"""
Script to check what users might exist on the AWS panel
"""

import requests
import re

def check_panel_users():
    """Check what users might exist on the panel"""
    
    base_url = "http://16.170.250.233"
    
    print("🔍 AWS Panel User Checker")
    print("=" * 50)
    print(f"Panel URL: {base_url}")
    print()
    
    # Common usernames to try
    test_usernames = [
        "admin", "administrator", "root", "user", "test", "demo",
        "Abhishek", "abhishek", "abhi", "user1", "user2",
        "admin@example.com", "user@example.com"
    ]
    
    try:
        # Create session
        session = requests.Session()
        
        # Get login page first
        print("📋 Getting login page...")
        response = session.get(f"{base_url}/login/", timeout=10)
        if response.status_code != 200:
            print("❌ Cannot access login page!")
            return
        
        # Extract CSRF token
        csrf_match = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', response.text)
        if not csrf_match:
            print("❌ No CSRF token found!")
            return
        
        csrf_token = csrf_match.group(1)
        print(f"✅ CSRF token obtained: {csrf_token[:20]}...")
        print()
        
        # Try different usernames with a simple password
        print("🔑 Testing usernames with password 'password'...")
        print("-" * 50)
        
        for username in test_usernames:
            print(f"Testing: {username:<15}", end=" ")
            
            # Try to login with this username
            login_data = {
                'username': username,
                'password': 'password',  # Try common password
                'csrfmiddlewaretoken': csrf_token
            }
            
            try:
                response = session.post(f"{base_url}/login/", data=login_data, timeout=5)
                
                if response.status_code == 200:
                    content = response.text.lower()
                    
                    # Check if we're still on login page
                    if 'login' in content and 'username' in content:
                        # Check for specific error messages
                        if 'invalid' in content:
                            print("❌ Invalid credentials")
                        elif 'incorrect' in content:
                            print("❌ Incorrect credentials")
                        elif 'does not exist' in content or 'not found' in content:
                            print("❌ User does not exist")
                        else:
                            print("❌ Login failed (generic)")
                    else:
                        print("✅ SUCCESS! User exists!")
                        break
                else:
                    print(f"❌ HTTP {response.status_code}")
                    
            except Exception as e:
                print(f"❌ Error: {str(e)[:20]}")
            
            # Small delay to avoid overwhelming the server
            import time
            time.sleep(0.5)
        
        print()
        print("💡 Tips:")
        print("1. Check your AWS panel admin interface for existing users")
        print("2. Try common passwords: password, 123456, admin, root")
        print("3. Look for user creation/registration options")
        print("4. Check if there's a 'forgot password' feature")
        
    except Exception as e:
        print(f"💥 Error: {str(e)}")

if __name__ == "__main__":
    check_panel_users()
