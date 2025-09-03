#!/usr/bin/env python3
"""
Script to properly convert template tags from {} format to ## format
"""

import os
import re
import glob

def fix_template_tags():
    """Fix template tags from {} to ## format properly"""
    
    # Get all template files
    template_dir = "templates"
    template_files = glob.glob(os.path.join(template_dir, "*.py"))
    
    print(f"🔍 Found {len(template_files)} template files")
    
    converted_files = 0
    
    for template_file in template_files:
        try:
            print(f"📝 Processing: {os.path.basename(template_file)}")
            
            # Read the file
            with open(template_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            original_content = content
            file_converted = False
            
            # First, fix the incorrectly converted tags (remove backslashes)
            # Replace \##tag\## with ##tag##
            content = re.sub(r'\\##([^#]+)\\##', r'##\1##', content)
            
            # Also fix any remaining \##tag## patterns
            content = re.sub(r'\\##([^#]+)##', r'##\1##', content)
            
            # Also fix any remaining ##tag\## patterns  
            content = re.sub(r'##([^#]+)\\##', r'##\1##', content)
            
            # Now convert any remaining {tag} patterns to ##tag##
            content = re.sub(r'\{([^}]+)\}', r'##\1##', content)
            
            # Write back if changes were made
            if content != original_content:
                with open(template_file, 'w', encoding='utf-8') as f:
                    f.write(content)
                converted_files += 1
                print(f"  ✅ Fixed: {os.path.basename(template_file)}")
            else:
                print(f"  ℹ️ No changes needed: {os.path.basename(template_file)}")
                
        except Exception as e:
            print(f"  ❌ Error processing {template_file}: {str(e)}")
    
    print(f"\n🎉 Fix complete!")
    print(f"📊 Files processed: {len(template_files)}")
    print(f"✅ Files fixed: {converted_files}")
    print(f"📝 Tags now properly in ## format")

def show_examples():
    """Show examples of proper tag format"""
    print("\n📋 PROPER TAG FORMAT EXAMPLES:")
    print("=" * 50)
    
    examples = [
        ("{receiver_email}", "##receiver_email##"),
        ("{intro_phrase}", "##intro_phrase##"),
        ("{firm_name}", "##firm_name##"),
        ("{amount}", "##amount##"),
        ("{payment_method}", "##payment_method##"),
        ("{smtp_details['tfn']}", "##smtp_details['tfn']##"),
        ("{full_name}", "##full_name##"),
        ("{get_random_address()}", "##get_random_address()##"),
        ("{get_random_quote()}", "##get_random_quote()##"),
        ("{PRICE}", "##PRICE##"),
        ("{DATE}", "##DATE##"),
        ("{NAME}", "##NAME##"),
        ("{EMAIL}", "##EMAIL##"),
        ("{TFN}", "##TFN##"),
    ]
    
    for old_tag, new_tag in examples:
        print(f"  {old_tag} → {new_tag}")
    
    print("\n❌ WRONG FORMAT (with backslashes):")
    print("  \\##receiver_email\\##")
    print("  \\##intro_phrase\\##")
    
    print("\n✅ CORRECT FORMAT:")
    print("  ##receiver_email##")
    print("  ##intro_phrase##")

if __name__ == "__main__":
    print("🔧 TEMPLATE TAG FIXER")
    print("=" * 50)
    print("Fixing template tags to proper ## format")
    print("Removing backslashes and ensuring clean ##tag## format")
    print()
    
    # Show examples first
    show_examples()
    
    print("\n" + "=" * 50)
    
    # Ask for confirmation
    response = input("Do you want to fix the tags? (y/n): ").lower().strip()
    
    if response in ['y', 'yes', 'ok', 'proceed']:
        fix_template_tags()
        print("\n✅ All templates have been fixed!")
        print("📝 Template tags are now in proper ## format")
        print("🔄 No more backslashes in tags")
    else:
        print("❌ Fix cancelled")
