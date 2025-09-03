#!/usr/bin/env python3
"""
Debug script that mimics exactly what AI Mailer Pro does during login
"""

import requests
import re

class AWSPanelConnection:
    """Connection to AWS hosted admin panel - exact copy from login.py"""
    def __init__(self):
        self.base_url = "http://16.170.250.233"
        self.session = None
        self.is_connected = False
        self.user_data = None
    
    def login(self, username, password):
        """Login to AWS admin panel - exact copy from login.py"""
        try:
            print(f"[AWS Panel] Attempting login for user: {username}")
            print(f"[AWS Panel] Connecting to: {self.base_url}")
            
            # Create session
            self.session = requests.Session()
            
            # Get login page to get CSRF token
            response = self.session.get(f"{self.base_url}/", timeout=10)
            if response.status_code != 200:
                return False, f"Could not access panel: {response.status_code}"
            
            # Extract CSRF token
            import re
            csrf_match = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', response.text)
            if not csrf_match:
                return False, "Could not get CSRF token"
            
            csrf_token = csrf_match.group(1)
            print(f"[AWS Panel] CSRF token obtained: {csrf_token[:20]}...")
            
            # Login data
            login_data = {
                'username': username,
                'password': password,
                'csrfmiddlewaretoken': csrf_token
            }
            
            # Submit login
            print(f"[AWS Panel] Submitting login data...")
            response = self.session.post(f"{self.base_url}/", data=login_data, timeout=10)
            
            print(f"[AWS Panel] Login response status: {response.status_code}")
            print(f"[AWS Panel] Response URL: {response.url}")
            
            # Check if login was successful
            if response.status_code == 200:
                # Enhanced login success detection
                response_text = response.text.lower()
                
                # Look for success indicators
                success_indicators = ['dashboard', 'welcome', 'logout', 'profile', 'admin', 'user created']
                failure_indicators = ['login', 'username', 'password', 'invalid', 'incorrect']
                
                success_count = sum(1 for indicator in success_indicators if indicator in response_text)
                failure_count = sum(1 for indicator in failure_indicators if indicator in response_text)
                
                print(f"[AWS Panel] Success indicators found: {success_count}")
                print(f"[AWS Panel] Failure indicators found: {failure_count}")
                
                # Check if we're redirected away from login page
                if response.url != f"{self.base_url}/" and response.url != f"{self.base_url}/login/":
                    print(f"[AWS Panel] Redirected to: {response.url}")
                    self.is_connected = True
                    self.user_data = {'username': username, 'role': 'panel_user'}
                    print(f"[AWS Panel] Login successful! (redirect detected)")
                    return True, "Login successful!"
                
                # Check content-based success
                if success_count > failure_count:
                    self.is_connected = True
                    self.user_data = {'username': username, 'role': 'panel_user'}
                    print(f"[AWS Panel] Login successful! (content analysis)")
                    return True, "Login successful!"
                else:
                    print(f"[AWS Panel] Still on login page - login failed")
                    return False, "Invalid username or password"
            else:
                return False, f"Login failed with status: {response.status_code}"
                
        except Exception as e:
            return False, f"Login error: {str(e)}"

def test_ai_mailer_login():
    """Test exactly what AI Mailer Pro does"""
    
    print("🔍 Debugging AI Mailer Pro Login")
    print("=" * 50)
    print("Testing with credentials: test / 123456")
    print()
    
    # Create the same connection object that AI Mailer Pro uses
    aws_connection = AWSPanelConnection()
    
    # Try to login exactly like AI Mailer Pro does
    success, message = aws_connection.login('test', '123456')
    
    print()
    print("🎯 Login Result:")
    print(f"Success: {success}")
    print(f"Message: {message}")
    
    if success:
        print("✅ Login should work in AI Mailer Pro!")
    else:
        print("❌ Login failed - this explains why AI Mailer Pro shows error")
        print()
        print("💡 The issue is in the login detection logic")
        print("   We need to fix the success/failure detection")

if __name__ == "__main__":
    test_ai_mailer_login()
