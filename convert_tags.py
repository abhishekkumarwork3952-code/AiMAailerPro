#!/usr/bin/env python3
"""
Script to convert template tags from {} format to ## format
"""

import os
import re
import glob

def convert_template_tags():
    """Convert all template tags from {} to ## format"""
    
    # Get all template files
    template_dir = "templates"
    template_files = glob.glob(os.path.join(template_dir, "*.py"))
    
    print(f"🔍 Found {len(template_files)} template files")
    
    # Tags to convert (common tags found in templates)
    tags_to_convert = [
        r'\{receiver_email\}',
        r'\{intro_phrase\}',
        r'\{firm_name\}',
        r'\{amount\}',
        r'\{payment_method\}',
        r'\{smtp_details\[\'tfn\'\]\}',
        r'\{full_name\}',
        r'\{get_random_address\(\)\}',
        r'\{get_random_quote\(\)\}',
        r'\{datetime\.now\(\)\.strftime\("%A, %B %d, %Y"\)\}',
        r'\{random\.choice\(\[.*?\]\)\}',
        r'\{random\.randint\(.*?\)\}',
        r'\{random\.uniform\(.*?\)\}',
        r'\{smtp_details\[\'sender_email\'\]\}',
        r'\{smtp_details\[\'sender_name\'\]\}',
        r'\{smtp_details\[\'tfn\'\]\}',
        r'\{smtp_details\[.*?\]\}',
        r'\{receiver_email\}',
        r'\{email\}',
        r'\{name\}',
        r'\{first_name\}',
        r'\{last_name\}',
        r'\{domain\}',
        r'\{date\}',
        r'\{time\}',
        r'\{day\}',
        r'\{month\}',
        r'\{year\}',
        r'\{random_number\}',
        r'\{random_name\}',
        r'\{random_company\}',
        r'\{random_phone\}',
        r'\{column_1\}',
        r'\{column_2\}',
        r'\{column_3\}',
        r'\{timestamp\}',
        r'\{email_prefix\}',
        r'\{email_suffix\}',
        r'\{random_color\}',
        r'\{random_city\}',
        r'\{random_country\}',
        r'\{PRICE\}',
        r'\{DATE\}',
        r'\{NAME\}',
        r'\{EMAIL\}',
        r'\{TFN\}',
        r'\{price\}',
        r'\{date\}',
        r'\{name\}',
        r'\{email\}',
        r'\{tfn\}',
        r'\{Price\}',
        r'\{Date\}',
        r'\{Name\}',
        r'\{Email\}',
        r'\{Tfn\}'
    ]
    
    converted_files = 0
    
    for template_file in template_files:
        try:
            print(f"📝 Processing: {os.path.basename(template_file)}")
            
            # Read the file
            with open(template_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            original_content = content
            file_converted = False
            
            # Convert each tag
            for tag_pattern in tags_to_convert:
                # Find all matches
                matches = re.findall(tag_pattern, content)
                if matches:
                    print(f"  🔄 Converting tag: {tag_pattern}")
                    
                    # Replace {tag} with ##tag##
                    new_tag = tag_pattern.replace('{', '##').replace('}', '##')
                    content = re.sub(tag_pattern, new_tag, content)
                    file_converted = True
            
            # Also convert any remaining {variable} patterns to ##variable##
            # This catches any tags we might have missed
            remaining_tags = re.findall(r'\{([^}]+)\}', content)
            if remaining_tags:
                print(f"  🔄 Converting remaining tags: {remaining_tags}")
                content = re.sub(r'\{([^}]+)\}', r'##\1##', content)
                file_converted = True
            
            # Write back if changes were made
            if file_converted:
                with open(template_file, 'w', encoding='utf-8') as f:
                    f.write(content)
                converted_files += 1
                print(f"  ✅ Converted: {os.path.basename(template_file)}")
            else:
                print(f"  ℹ️ No tags found: {os.path.basename(template_file)}")
                
        except Exception as e:
            print(f"  ❌ Error processing {template_file}: {str(e)}")
    
    print(f"\n🎉 Conversion complete!")
    print(f"📊 Files processed: {len(template_files)}")
    print(f"✅ Files converted: {converted_files}")
    print(f"📝 Tags converted from {{}} to ## format")

def show_conversion_examples():
    """Show examples of tag conversion"""
    print("\n📋 TAG CONVERSION EXAMPLES:")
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
    
    print("\n💡 Benefits:")
    print("  • Users won't confuse template tags with Python variables")
    print("  • Clear distinction between template placeholders and code")
    print("  • Easier to identify and replace tags in templates")

if __name__ == "__main__":
    print("🔄 TEMPLATE TAG CONVERTER")
    print("=" * 50)
    print("Converting template tags from {} format to ## format")
    print("This will help users distinguish between template tags and Python variables")
    print()
    
    # Show examples first
    show_conversion_examples()
    
    print("\n" + "=" * 50)
    
    # Ask for confirmation
    response = input("Do you want to proceed with the conversion? (y/n): ").lower().strip()
    
    if response in ['y', 'yes', 'ok', 'proceed']:
        convert_template_tags()
        print("\n✅ All templates have been updated!")
        print("📝 Template tags are now in ## format")
        print("🔄 You can now update the tag replacement logic in login.py")
    else:
        print("❌ Conversion cancelled")
