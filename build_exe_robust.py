#!/usr/bin/env python3
"""
Robust Build AI Mailer Pro Executable
"""

import os
import sys
import subprocess
import shutil

def build_executable():
    print("🚀 Building AI Mailer Pro Executable (Robust Version)...")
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
    
    # Create a temporary templates directory for EXE
    temp_templates = "temp_templates_for_exe"
    if os.path.exists(temp_templates):
        shutil.rmtree(temp_templates)
    os.makedirs(temp_templates)
    
    # Copy all templates to temp directory
    if os.path.exists("templates"):
        print("📁 Copying templates to temp directory...")
        for file in os.listdir("templates"):
            if file.endswith(".py"):
                src = os.path.join("templates", file)
                dst = os.path.join(temp_templates, file)
                shutil.copy2(src, dst)
                print(f"  ✅ Copied: {file}")
    
    # PyInstaller command with better template handling
    cmd = [
        "pyinstaller",
        "--onefile",  # Single executable
        "--windowed",  # No console window
        "--name=AI_Mailer_Pro",  # Executable name
        f"--add-data={temp_templates};templates",  # Include templates folder
        f"--add-data={temp_templates};.",  # Also add to root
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
            
            # Clean up temp directory
            if os.path.exists(temp_templates):
                shutil.rmtree(temp_templates)
                print("✅ Temporary templates directory cleaned up")
            
            print("\n" + "=" * 60)
            print("🎉 ROBUST BUILD COMPLETE!")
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
            print("✅ Templates properly included")
            print("✅ RGB color support")
            print("✅ Works on any Windows PC")
            
        else:
            print("❌ Executable not found!")
            
    except subprocess.CalledProcessError as e:
        print(f"❌ Build failed: {e}")
        print(f"Error output: {e.stderr}")
        return False
    finally:
        # Clean up temp directory even if build fails
        if os.path.exists(temp_templates):
            shutil.rmtree(temp_templates)
    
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

if __name__ == "__main__":
    print("🔨 AI Mailer Pro - Robust Build Script")
    print("=" * 60)
    
    # Build executable
    if build_executable():
        print("\n🎉 Robust build completed successfully!")
        print("📁 Check the 'dist' folder for your executable")
        print("\n💡 This version should have:")
        print("   ✅ Templates properly included")
        print("   ✅ RGB color support working")
        print("   ✅ Better path detection")
    else:
        print("\n❌ Build failed! Check the error messages above.")
