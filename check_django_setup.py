#!/usr/bin/env python3
"""
Script to check Django application setup and look for default users
"""

import requests
import re

def check_django_setup():
    """Check Django application setup"""
    
    base_url = "http://16.170.250.233"
    
    print("🔍 Django Application Setup Checker")
    print("=" * 50)
    print(f"Base URL: {base_url}")
    print()
    
    try:
        session = requests.Session()
        
        # Check root page for any setup information
        print("📋 Checking root page for setup info...")
        response = session.get(base_url, timeout=10)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            content = response.text.lower()
            
            # Look for setup indicators
            setup_indicators = [
                'setup', 'installation', 'first time', 'welcome', 'getting started',
                'configure', 'initial', 'default', 'demo', 'example'
            ]
            
            found_indicators = []
            for indicator in setup_indicators:
                if indicator in content:
                    found_indicators.append(indicator)
            
            if found_indicators:
                print(f"✅ Found setup indicators: {', '.join(found_indicators)}")
            else:
                print("❌ No setup indicators found")
            
            # Look for any default credentials mentioned
            default_creds = re.findall(r'default[^:]*:?\s*([^\s\n]+)', response.text, re.IGNORECASE)
            if default_creds:
                print(f"🔑 Found potential default credentials: {default_creds}")
            
            # Show page content preview
            print(f"\n📄 Root page preview:")
            print("-" * 50)
            preview = response.text[:500].replace('\n', '\n  ')
            print(f"  {preview}")
            if len(response.text) > 500:
                print("  ... (truncated)")
        
        print()
        
        # Check admin page for more details
        print("🔍 Checking admin page for setup info...")
        admin_response = session.get(f"{base_url}/admin/", timeout=10)
        
        if admin_response.status_code == 200:
            admin_content = admin_response.text.lower()
            
            # Look for Django version info
            django_version = re.search(r'django[^0-9]*([0-9]+\.[0-9]+)', admin_content)
            if django_version:
                print(f"🐍 Django version: {django_version.group(1)}")
            
            # Look for any help text or instructions
            help_text = re.findall(r'<p[^>]*>([^<]+)</p>', admin_response.text)
            if help_text:
                print(f"💡 Help text found: {len(help_text)} paragraphs")
                for text in help_text[:3]:  # Show first 3
                    if any(keyword in text.lower() for keyword in ['help', 'setup', 'create', 'user']):
                        print(f"    - {text.strip()}")
        
        print()
        
        # Check for any configuration files or setup endpoints
        print("🔍 Checking for configuration endpoints...")
        config_endpoints = [
            "/setup/", "/install/", "/config/", "/settings/", "/init/",
            "/first-run/", "/welcome/", "/help/", "/docs/", "/readme"
        ]
        
        for endpoint in config_endpoints:
            full_url = base_url + endpoint
            print(f"Checking: {endpoint:<15}", end=" ")
            
            try:
                response = session.get(full_url, timeout=5)
                if response.status_code == 200:
                    print(f"✅ Found (Status: {response.status_code})")
                    content = response.text.lower()
                    if 'setup' in content or 'install' in content:
                        print(f"    📋 Contains setup information")
                else:
                    print(f"❌ Not found")
            except:
                print("❌ Error")
        
        print()
        print("💡 Recommendations:")
        print("1. Check your AWS EC2 instance for Django application files")
        print("2. Look for a 'manage.py' file in your application directory")
        print("3. Try to create a superuser using: python manage.py createsuperuser")
        print("4. Check if there are any environment variables with default credentials")
        print("5. Look for any README or setup documentation")
        
    except Exception as e:
        print(f"💥 Error: {str(e)}")

if __name__ == "__main__":
    check_django_setup()
