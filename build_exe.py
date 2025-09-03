#!/usr/bin/env python3
"""
Build AI Mailer Pro Executable
"""

import os
import sys
import subprocess
import shutil

def build_executable():
    print("🚀 Building AI Mailer Pro Executable...")
    print("=" * 60)
    
    # Check if PyInstaller is installed
    try:
        import PyInstaller
        print("✅ PyInstaller found")
    except ImportError:
        print("❌ PyInstaller not found. Installing...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)
        print("✅ PyInstaller installed")
    
    # Create build directory
    build_dir = "build"
    dist_dir = "dist"
    
    if os.path.exists(build_dir):
        shutil.rmtree(build_dir)
    if os.path.exists(dist_dir):
        shutil.rmtree(dist_dir)
    
    print("📁 Creating build directories...")
    
    # PyInstaller command
    cmd = [
        "pyinstaller",
        "--onefile",  # Single executable
        "--windowed",  # No console window
        "--name=AI_Mailer_Pro",  # Executable name
        "--add-data=templates;templates",  # Include templates folder
        "--add-data=templates;.",  # Also add to root
        "--hidden-import=tkinter",
        "--hidden-import=tkinter.ttk",
        "--hidden-import=tkinter.messagebox",
        "--hidden-import=tkinter.filedialog",
        "--hidden-import=tkinter.simpledialog",
        "--hidden-import=requests",
        "--hidden-import=json",
        "--hidden-import=os",
        "--hidden-import=sys",
        "--hidden-import=datetime",
        "--hidden-import=threading",
        "--hidden-import=smtplib",
        "--hidden-import=email",
        "--hidden-import=csv",
        "--hidden-import=re",
        "--hidden-import=time",
        "--hidden-import=random",
        "--hidden-import=webbrowser",
        "--hidden-import=subprocess",
        "--hidden-import=shutil",
        "--hidden-import=tempfile",
        "--hidden-import=urllib",
        "--hidden-import=ssl",
        "--hidden-import=socket",
        "--hidden-import=base64",
        "--hidden-import=hashlib",
        "--hidden-import=uuid",
        "--hidden-import=platform",
        "--hidden-import=psutil",
        "--clean",  # Clean cache
        "--noconfirm",  # Don't ask for confirmation
        "login.py"  # Main script
    ]
    
    print("🔨 Building executable...")
    print(f"Command: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("✅ Build successful!")
        
        # Check if executable was created
        exe_path = os.path.join(dist_dir, "AI_Mailer_Pro.exe")
        if os.path.exists(exe_path):
            size = os.path.getsize(exe_path) / (1024 * 1024)  # Size in MB
            print(f"✅ Executable created: {exe_path}")
            print(f"📦 Size: {size:.2f} MB")
            
            # Create a simple launcher script
            create_launcher()
            
            print("\n" + "=" * 60)
            print("🎉 BUILD COMPLETE!")
            print("=" * 60)
            print(f"📁 Executable: {exe_path}")
            print(f"📁 Size: {size:.2f} MB")
            print("\n📋 Instructions:")
            print("1. Copy the executable to any computer")
            print("2. Double-click to run")
            print("3. No Python installation required!")
            print("\n🔧 Features:")
            print("✅ Single file executable")
            print("✅ No console window")
            print("✅ Includes all templates")
            print("✅ Works on any Windows PC")
            
        else:
            print("❌ Executable not found!")
            
    except subprocess.CalledProcessError as e:
        print(f"❌ Build failed: {e}")
        print(f"Error output: {e.stderr}")
        return False
    
    return True

def create_launcher():
    """Create a simple launcher script"""
    launcher_content = '''@echo off
echo ========================================
echo    AI Mailer Pro - Enterprise Edition
echo ========================================
echo.
echo Starting application...
echo.
AI_Mailer_Pro.exe
pause
'''
    
    with open("launch_ai_mailer.bat", "w") as f:
        f.write(launcher_content)
    
    print("✅ Launcher script created: launch_ai_mailer.bat")

def create_readme():
    """Create README for the executable"""
    readme_content = '''# AI Mailer Pro - Enterprise Edition

## 🚀 Installation & Usage

### Method 1: Direct Execution
1. Double-click `AI_Mailer_Pro.exe`
2. Enter your credentials
3. Start using the application

### Method 2: Using Launcher
1. Double-click `launch_ai_mailer.bat`
2. Follow the prompts
3. Application will start automatically

## 🔐 Login Credentials

### Valid Users:
- **A1** (from AWS Panel)
- **bhuchak** (from AWS Panel)
- **admin, demo, test** (additional)

### AWS Panel:
- **URL:** http://16.170.248.240:8000
- **Note:** Panel uses web-based login

## 🎯 Features

### Email Features:
- ✅ Custom HTML templates
- ✅ Multiple SMTP configurations
- ✅ Data splitting and processing
- ✅ Tag replacement system
- ✅ Professional GUI interface

### Security Features:
- ✅ Session management
- ✅ Auto-logout (30 minutes)
- ✅ Secure credential handling
- ✅ Complete data cleanup

### Templates Included:
- Amazon, Bank of America, Bestbuy
- Binance, Blockchain, Capital One
- Cashapp, Citi Bank, Coinbase
- Geek Squad, Home Depot, McAfee
- Metamask, Netflix, Norton360
- PayPal, Target, Trendmicro
- US Bank, Venmo, Walmart
- Webroot, Wells Fargo, Western Union

## 🔧 System Requirements

- **OS:** Windows 7/8/10/11
- **RAM:** 2GB minimum
- **Storage:** 100MB free space
- **Network:** Internet connection for AWS panel

## 📞 Support

For support or questions:
- Check the application logs
- Verify AWS panel connectivity
- Ensure valid credentials

## 🚨 Important Notes

1. **First Run:** May take longer to start
2. **Antivirus:** May flag as suspicious (false positive)
3. **Permissions:** Run as administrator if needed
4. **Network:** Requires internet for AWS panel access

---
**AI Mailer Pro - Enterprise Edition**
*Professional Email Marketing Solution*
'''
    
    with open("README_EXECUTABLE.txt", "w", encoding='utf-8') as f:
        f.write(readme_content)
    
    print("✅ README created: README_EXECUTABLE.txt")

if __name__ == "__main__":
    print("🔨 AI Mailer Pro - Build Script")
    print("=" * 60)
    
    # Build executable
    if build_executable():
        # Create additional files
        create_readme()
        
        print("\n🎉 All files created successfully!")
        print("📁 Check the 'dist' folder for your executable")
    else:
        print("\n❌ Build failed! Check the error messages above.")
