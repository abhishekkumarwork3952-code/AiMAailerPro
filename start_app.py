#!/usr/bin/env python3
"""
AI Mailer Pro - Application Launcher
Starts the main application with simple popup login
"""

import os
import sys
import subprocess

def main():
    print("🚀 AI Mailer Pro - Starting Application...")
    print("=" * 50)
    
    # Check if login.py exists
    if not os.path.exists('login.py'):
        print("❌ Error: login.py not found!")
        print("Please make sure login.py is in the same directory.")
        return
    
    print("✅ Files found successfully")
    print("🔐 Starting with simple popup login...")
    print("\n📋 Instructions:")
    print("1. Enter your AWS panel credentials in the popup")
    print("2. Click 'Login' to connect to AWS Panel")
    print("3. Main application will start automatically")
    print("=" * 50)
    
    # Start the main application
    try:
        subprocess.run([sys.executable, 'login.py'], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Error starting application: {e}")
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")

if __name__ == "__main__":
    main()
