#!/usr/bin/env python3
"""
Script to explore the AWS panel structure and find login mechanisms
"""

import requests
import re

def explore_aws_panel():
    """Explore the AWS panel to find all endpoints and login mechanisms"""
    
    base_url = "http://16.170.250.233"
    
    print("🔍 AWS Panel Explorer")
    print("=" * 50)
    print(f"Base URL: {base_url}")
    print()
    
    # Common endpoints to check
    endpoints_to_check = [
        "/", "/login/", "/admin/", "/admin/login/", "/register/", "/signup/",
        "/users/", "/dashboard/", "/panel/", "/api/", "/auth/", "/user/",
        "/accounts/", "/account/", "/profile/", "/home/", "/main/"
    ]
    
    try:
        session = requests.Session()
        
        print("📋 Checking available endpoints...")
        print("-" * 50)
        
        for endpoint in endpoints_to_check:
            full_url = base_url + endpoint
            print(f"Checking: {endpoint:<20}", end=" ")
            
            try:
                response = session.get(full_url, timeout=5)
                print(f"Status: {response.status_code}")
                
                if response.status_code == 200:
                    content = response.text.lower()
                    
                    # Analyze the page content
                    if 'login' in content:
                        print(f"    🔑 Contains login form")
                    if 'register' in content or 'signup' in content:
                        print(f"    📝 Contains registration form")
                    if 'dashboard' in content:
                        print(f"    📊 Contains dashboard content")
                    if 'admin' in content:
                        print(f"    👑 Contains admin content")
                    if 'user' in content:
                        print(f"    👤 Contains user content")
                    
                    # Check for forms
                    forms = re.findall(r'<form[^>]*>', response.text)
                    if forms:
                        print(f"    📋 Found {len(forms)} form(s)")
                        
                        # Check form actions
                        for form in forms:
                            action_match = re.search(r'action="([^"]*)"', form)
                            if action_match:
                                action = action_match.group(1)
                                if action:
                                    print(f"        Form action: {action}")
                                else:
                                    print(f"        Form action: same page")
                    
                    # Check for links
                    links = re.findall(r'href="([^"]*)"', response.text)
                    internal_links = [link for link in links if link.startswith('/') and not link.startswith('//')]
                    if internal_links:
                        print(f"    🔗 Found {len(internal_links)} internal links")
                        for link in internal_links[:5]:  # Show first 5
                            print(f"        {link}")
                        if len(internal_links) > 5:
                            print(f"        ... and {len(internal_links) - 5} more")
                
                elif response.status_code == 404:
                    print("    ❌ Not found")
                elif response.status_code == 403:
                    print("    🚫 Forbidden")
                elif response.status_code == 302 or response.status_code == 301:
                    print(f"    🔄 Redirect ({response.status_code})")
                    if 'Location' in response.headers:
                        print(f"        Redirects to: {response.headers['Location']}")
                else:
                    print(f"    ⚠️  Other status: {response.status_code}")
                    
            except Exception as e:
                print(f"    💥 Error: {str(e)[:20]}")
            
            print()
        
        # Try to find hidden endpoints by checking robots.txt and sitemap
        print("🔍 Checking for hidden files...")
        print("-" * 50)
        
        hidden_files = ["/robots.txt", "/sitemap.xml", "/.well-known/", "/api/", "/v1/", "/v2/"]
        
        for hidden_file in hidden_files:
            full_url = base_url + hidden_file
            print(f"Checking: {hidden_file:<20}", end=" ")
            
            try:
                response = session.get(full_url, timeout=5)
                print(f"Status: {response.status_code}")
                
                if response.status_code == 200:
                    if hidden_file == "/robots.txt":
                        print(f"    📄 Robots.txt content: {response.text[:100]}...")
                    elif hidden_file == "/sitemap.xml":
                        print(f"    🗺️  Sitemap found")
                    else:
                        print(f"    📁 File accessible")
                        
            except Exception as e:
                print(f"    💥 Error: {str(e)[:20]}")
        
        print()
        print("💡 Analysis:")
        print("1. Check which endpoints return 200 status")
        print("2. Look for forms with different actions")
        print("3. Check if there are API endpoints")
        print("4. Look for redirects that might lead to login")
        
    except Exception as e:
        print(f"💥 Error: {str(e)}")

if __name__ == "__main__":
    explore_aws_panel()
