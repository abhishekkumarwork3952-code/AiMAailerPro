#!/usr/bin/env python3
"""
Script to test the exact user credentials created on the AWS panel
"""

import requests
import re

def test_user_login():
    """Test the exact user credentials"""
    
    base_url = "http://16.170.250.233"
    
    print("🔍 Testing User Login with Created Credentials")
    print("=" * 60)
    print(f"Panel URL: {base_url}")
    print()
    
    # Test with the credentials you created
    test_credentials = [
        ("Abhishek", "198"),  # Original credentials
        ("AA", "password"),   # User from console output
        ("test", "test123"),  # Common test user
        ("admin", "admin"),   # If you created admin user
    ]
    
    try:
        session = requests.Session()
        
        # Get login page
        print("📋 Getting login page...")
        response = session.get(f"{base_url}/login/", timeout=10)
        print(f"Status: {response.status_code}")
        
        if response.status_code != 200:
            print("❌ Cannot access login page!")
            return
        
        # Extract CSRF token
        csrf_match = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', response.text)
        if not csrf_match:
            print("❌ No CSRF token found!")
            return
        
        csrf_token = csrf_match.group(1)
        print(f"✅ CSRF token: {csrf_token[:20]}...")
        print()
        
        # Test each set of credentials
        print("🔑 Testing created user credentials...")
        print("-" * 60)
        
        for username, password in test_credentials:
            print(f"Testing: {username:<15} / {password:<15}", end=" ")
            
            login_data = {
                'username': username,
                'password': password,
                'csrfmiddlewaretoken': csrf_token
            }
            
            try:
                response = session.post(f"{base_url}/login/", data=login_data, timeout=5)
                
                if response.status_code == 200:
                    content = response.text.lower()
                    
                    # Enhanced analysis
                    success_indicators = ['dashboard', 'welcome', 'logout', 'profile', 'admin']
                    failure_indicators = ['login', 'username', 'password', 'invalid', 'incorrect']
                    
                    success_count = sum(1 for indicator in success_indicators if indicator in content)
                    failure_count = sum(1 for indicator in failure_indicators if indicator in content)
                    
                    print(f"Status: {response.status_code}")
                    print(f"    Success indicators: {success_count}")
                    print(f"    Failure indicators: {failure_count}")
                    
                    # Check if we're still on login page
                    if 'login' in content and 'username' in content:
                        print("    ❌ Still on login page - login failed")
                        
                        # Look for specific error messages
                        if 'invalid' in content:
                            print("    🚫 Error: Invalid credentials")
                        elif 'incorrect' in content:
                            print("    🚫 Error: Incorrect credentials")
                        elif 'does not exist' in content:
                            print("    🚫 Error: User does not exist")
                        else:
                            print("    🚫 Error: Generic login failure")
                    else:
                        print("    ✅ SUCCESS! Login worked!")
                        print(f"    Redirected to: {response.url}")
                        break
                else:
                    print(f"❌ HTTP {response.status_code}")
                    
            except Exception as e:
                print(f"❌ Error: {str(e)[:20]}")
            
            print()
        
        print("💡 Troubleshooting Tips:")
        print("1. Check if users are marked as 'Active' in Django admin")
        print("2. Verify the exact username/password combination")
        print("3. Check if users have proper permissions")
        print("4. Try logging in directly in browser first")
        
    except Exception as e:
        print(f"💥 Error: {str(e)}")

if __name__ == "__main__":
    test_user_login()
