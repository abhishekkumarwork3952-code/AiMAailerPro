#!/usr/bin/env python3
"""
Script to convert template tags from ## format to single # format
"""

import os
import re
import glob

def convert_to_single_hash():
    """Convert template tags from ## format to single # format"""
    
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
            
            # Convert ##tag## to #tag#
            content = re.sub(r'##([^#]+)##', r'#\1#', content)
            
            # Write back if changes were made
            if content != original_content:
                with open(template_file, 'w', encoding='utf-8') as f:
                    f.write(content)
                converted_files += 1
                print(f"  ✅ Converted: {os.path.basename(template_file)}")
            else:
                print(f"  ℹ️ No changes needed: {os.path.basename(template_file)}")
                
        except Exception as e:
            print(f"  ❌ Error processing {template_file}: {str(e)}")
    
    print(f"\n🎉 Conversion complete!")
    print(f"📊 Files processed: {len(template_files)}")
    print(f"✅ Files converted: {converted_files}")
    print(f"📝 Tags now in single # format")

def show_examples():
    """Show examples of single hash tag format"""
    print("\n📋 SINGLE HASH TAG FORMAT EXAMPLES:")
    print("=" * 50)
    
    examples = [
        ("##receiver_email##", "#receiver_email#"),
        ("##intro_phrase##", "#intro_phrase#"),
        ("##firm_name##", "#firm_name#"),
        ("##amount##", "#amount#"),
        ("##payment_method##", "#payment_method#"),
        ("##smtp_details['tfn']##", "#smtp_details['tfn']#"),
        ("##full_name##", "#full_name#"),
        ("##get_random_address()##", "#get_random_address()#"),
        ("##get_random_quote()##", "#get_random_quote()#"),
        ("##PRICE##", "#PRICE#"),
        ("##DATE##", "#DATE#"),
        ("##NAME##", "#NAME#"),
        ("##EMAIL##", "#EMAIL#"),
        ("##TFN##", "#TFN#"),
    ]
    
    for old_tag, new_tag in examples:
        print(f"  {old_tag} → {new_tag}")
    
    print("\n❌ WRONG FORMAT (double hash):")
    print("  ##receiver_email##")
    print("  ##intro_phrase##")
    
    print("\n✅ CORRECT FORMAT (single hash):")
    print("  #receiver_email#")
    print("  #intro_phrase#")

if __name__ == "__main__":
    print("🔧 SINGLE HASH TAG CONVERTER")
    print("=" * 50)
    print("Converting template tags from ## format to single # format")
    print("Making tags cleaner and easier to read")
    print()
    
    # Show examples first
    show_examples()
    
    print("\n" + "=" * 50)
    
    # Ask for confirmation
    response = input("Do you want to convert to single # format? (y/n): ").lower().strip()
    
    if response in ['y', 'yes', 'ok', 'proceed']:
        convert_to_single_hash()
        print("\n✅ All templates have been converted!")
        print("📝 Template tags are now in single # format")
        print("🔄 Clean and simple tag format")
    else:
        print("❌ Conversion cancelled")
