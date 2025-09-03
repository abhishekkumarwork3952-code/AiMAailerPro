#!/usr/bin/env python3
"""
Script to test the admin login panel
"""

import requests
import re

def test_admin_login():
    """Test the admin login panel"""
    
    base_url = "http://16.170.250.233"
    
    print("🔍 AWS Admin Panel Login Test")
    print("=" * 50)
    print(f"Admin URL: {base_url}/admin/login/")
    print()
    
    # Common admin credentials
    admin_credentials = [
        ("admin", "admin"),
        ("admin", "password"),
        ("admin", "123456"),
        ("admin", "root"),
        ("administrator", "admin"),
        ("root", "root"),
        ("root", "password"),
        ("superuser", "admin"),
        ("admin", "admin123"),
        ("admin", "admin@123")
    ]
    
    try:
        session = requests.Session()
        
        # Get admin login page
        print("📋 Getting admin login page...")
        response = session.get(f"{base_url}/admin/login/", timeout=10)
        print(f"Status: {response.status_code}")
        print(f"URL: {response.url}")
        
        if response.status_code != 200:
            print("❌ Cannot access admin login page!")
            return
        
        # Extract CSRF token
        csrf_match = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', response.text)
        if not csrf_match:
            print("❌ No CSRF token found!")
            return
        
        csrf_token = csrf_match.group(1)
        print(f"✅ CSRF token: {csrf_token[:20]}...")
        print()
        
        # Check if this is Django admin
        if 'django' in response.text.lower() or 'admin' in response.text.lower():
            print("✅ This appears to be a Django admin panel!")
            print()
        
        # Try admin credentials
        print("🔑 Testing admin credentials...")
        print("-" * 50)
        
        for username, password in admin_credentials:
            print(f"Testing: {username:<15} / {password:<15}", end=" ")
            
            login_data = {
                'username': username,
                'password': password,
                'csrfmiddlewaretoken': csrf_token
            }
            
            try:
                response = session.post(f"{base_url}/admin/login/", data=login_data, timeout=5)
                
                if response.status_code == 200:
                    content = response.text.lower()
                    
                    # Check if we're still on login page
                    if 'login' in content and 'username' in content:
                        print("❌ Invalid credentials")
                    else:
                        print("✅ SUCCESS! Admin login worked!")
                        print(f"    Redirected to: {response.url}")
                        
                        # Check if we can access admin panel
                        admin_response = session.get(f"{base_url}/admin/", timeout=5)
                        if admin_response.status_code == 200:
                            admin_content = admin_response.text.lower()
                            if 'welcome' in admin_content or 'dashboard' in admin_content:
                                print("    ✅ Can access admin dashboard!")
                                
                                # Look for user management options
                                if 'user' in admin_content or 'users' in admin_content:
                                    print("    👤 User management found in admin!")
                                
                                # Show admin page preview
                                print(f"    📄 Admin page preview: {admin_response.text[:300]}...")
                        break
                else:
                    print(f"❌ HTTP {response.status_code}")
                    
            except Exception as e:
                print(f"❌ Error: {str(e)[:20]}")
            
            print()
        
        # If no admin login worked, check what the admin page shows
        print("🔍 Checking admin page structure...")
        print("-" * 50)
        
        admin_response = session.get(f"{base_url}/admin/", timeout=5)
        if admin_response.status_code == 200:
            admin_content = admin_response.text.lower()
            
            print("Admin page analysis:")
            if 'login' in admin_content:
                print("  🔑 Contains login form")
            if 'welcome' in admin_content:
                print("  👋 Contains welcome message")
            if 'user' in admin_content:
                print("  👤 Contains user management")
            if 'django' in admin_content:
                print("  🐍 Django admin detected")
            
            # Look for links to user management
            user_links = re.findall(r'href="([^"]*user[^"]*)"', admin_response.text)
            if user_links:
                print(f"  🔗 User-related links found: {user_links}")
        
    except Exception as e:
        print(f"💥 Error: {str(e)}")

if __name__ == "__main__":
    test_admin_login()
