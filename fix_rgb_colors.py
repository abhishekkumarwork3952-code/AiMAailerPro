#!/usr/bin/env python3
"""
Fix RGB Colors in Templates
Convert all rgb(r, g, b) colors to hex format
"""

import os
import re
import glob

def rgb_to_hex(r, g, b):
    """Convert RGB values to hex color"""
    return f"#{r:02x}{g:02x}{b:02x}".upper()

def fix_rgb_colors_in_file(file_path):
    """Fix RGB colors in a single file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Find and replace all rgb(r, g, b) patterns
        def replace_rgb(match):
            try:
                r = int(match.group(1))
                g = int(match.group(2))
                b = int(match.group(3))
                hex_color = rgb_to_hex(r, g, b)
                print(f"  🔄 {match.group(0)} → {hex_color}")
                return f"color: {hex_color}"
            except:
                return match.group(0)
        
        # Replace rgb(r, g, b) patterns
        content = re.sub(r'color:\s*rgb\((\d+),\s*(\d+),\s*(\d+)\)', replace_rgb, content)
        
        # Also replace background-color if present
        content = re.sub(r'background-color:\s*rgb\((\d+),\s*(\d+),\s*(\d+)\)', 
                        lambda m: f"background-color: {rgb_to_hex(int(m.group(1)), int(m.group(2)), int(m.group(3)))}", content)
        
        # Write back if changed
        if content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✅ Fixed: {file_path}")
            return True
        else:
            print(f"✅ No changes needed: {file_path}")
            return False
            
    except Exception as e:
        print(f"❌ Error processing {file_path}: {e}")
        return False

def main():
    print("🎨 Fixing RGB Colors in Templates...")
    print("=" * 50)
    
    # Find all template files
    template_files = glob.glob("templates/*.py")
    
    if not template_files:
        print("❌ No template files found!")
        return
    
    print(f"🔍 Found {len(template_files)} template files")
    
    fixed_count = 0
    total_count = len(template_files)
    
    for template_file in template_files:
        print(f"\n📁 Processing: {os.path.basename(template_file)}")
        if fix_rgb_colors_in_file(template_file):
            fixed_count += 1
    
    print("\n" + "=" * 50)
    print(f"🎉 RGB Color Fix Complete!")
    print(f"📊 Files processed: {total_count}")
    print(f"🔧 Files fixed: {fixed_count}")
    print(f"✅ Files unchanged: {total_count - fixed_count}")
    
    if fixed_count > 0:
        print("\n🚀 Now rebuild your executable!")
        print("python build_exe.py")

if __name__ == "__main__":
    main()
