#!/usr/bin/env python3
"""
Test Template Loading
"""

import os
import sys

def test_template_loading():
    print("🔍 Testing Template Loading...")
    print("=" * 50)
    
    # Check current directory
    print(f"Current directory: {os.getcwd()}")
    
    # Check if templates directory exists
    template_paths = ["templates", "New folder/templates", "New folder\\templates"]
    
    for template_path in template_paths:
        print(f"\n🔍 Checking: {template_path}")
        if os.path.exists(template_path):
            print(f"✅ Directory exists: {template_path}")
            try:
                files = os.listdir(template_path)
                py_files = [f for f in files if f.endswith(".py") and not f.startswith('_')]
                print(f"📁 Total files: {len(files)}")
                print(f"🐍 Python files: {len(py_files)}")
                
                if py_files:
                    print("📋 Templates found:")
                    for i, template in enumerate(py_files[:10]):  # Show first 10
                        template_name = template[:-3]
                        print(f"  {i+1}. {template_name}")
                    if len(py_files) > 10:
                        print(f"  ... and {len(py_files) - 10} more")
                else:
                    print("❌ No Python template files found")
                    
            except Exception as e:
                print(f"❌ Error reading directory: {e}")
        else:
            print(f"❌ Directory does not exist: {template_path}")
    
    # Test template loading logic
    print("\n🧪 Testing Template Loading Logic...")
    try:
        templates = []
        for template_path in template_paths:
            if os.path.exists(template_path):
                print(f"🔍 Scanning: {template_path}")
                for f in os.listdir(template_path):
                    if f.endswith(".py") and not f.startswith('_'):
                        template_name = f[:-3]
                        templates.append(template_name)
                        print(f"  ✅ Added: {template_name}")
        
        # Remove duplicates
        unique_templates = []
        for template in templates:
            if template not in unique_templates:
                unique_templates.append(template)
        
        print(f"\n🎯 Final Results:")
        print(f"Total templates found: {len(unique_templates)}")
        if unique_templates:
            print("Templates:")
            for i, template in enumerate(unique_templates):
                print(f"  {i+1}. {template}")
        else:
            print("❌ No templates loaded!")
            
    except Exception as e:
        print(f"❌ Error in template loading logic: {e}")

if __name__ == "__main__":
    test_template_loading()
