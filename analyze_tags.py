#!/usr/bin/env python3
"""
Script to analyze all tags in templates and categorize them
"""

import os
import re
import glob
from collections import defaultdict

def analyze_all_tags():
    """Analyze all tags in templates and categorize them"""
    
    # Get all template files
    template_dir = "templates"
    template_files = glob.glob(os.path.join(template_dir, "*.py"))
    
    print(f"🔍 Analyzing {len(template_files)} template files")
    
    all_tags = set()
    tag_usage = defaultdict(list)
    
    for template_file in template_files:
        try:
            template_name = os.path.basename(template_file)
            
            # Read the file
            with open(template_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Find all #tag# patterns
            tags = re.findall(r'#([^#]+)#', content)
            
            for tag in tags:
                all_tags.add(tag)
                tag_usage[tag].append(template_name)
                
        except Exception as e:
            print(f"  ❌ Error processing {template_file}: {str(e)}")
    
    # Categorize tags
    personalized_tags = {
        'receiver_email', 'email', 'name', 'first_name', 'last_name', 
        'domain', 'email_prefix', 'email_suffix', 'PRICE', 'DATE', 
        'NAME', 'EMAIL', 'TFN', 'price', 'date', 'name', 'email', 
        'tfn', 'Price', 'Date', 'Name', 'Email', 'Tfn'
    }
    
    dynamic_tags = {
        'intro_phrase', 'firm_name', 'amount', 'payment_method', 
        'full_name', 'get_random_address()', 'get_random_quote()',
        'random.uniform(280.50, 1600.50):.2f', 'random.choice([.*?])',
        'random.randint(.*?)', 'datetime.now().strftime("%A, %B %d, %Y")'
    }
    
    smtp_tags = {
        'smtp_details[\'tfn\']', 'smtp_details[\'sender_email\']', 
        'smtp_details[\'sender_name\']', 'from_address', 'smtp_server', 
        'smtp_port'
    }
    
    system_tags = {
        'e', 'index + 1', 'total_emails', 'self.file_path'
    }
    
    print(f"\n📊 TAG ANALYSIS RESULTS")
    print("=" * 60)
    print(f"Total unique tags found: {len(all_tags)}")
    
    # Show all tags
    print(f"\n🏷️ ALL TAGS FOUND:")
    print("-" * 40)
    for tag in sorted(all_tags):
        usage_count = len(tag_usage[tag])
        print(f"  #{tag}# (used in {usage_count} templates)")
    
    # Categorize and show
    print(f"\n🎯 PERSONALIZED TAGS (from CSV/User Data):")
    print("-" * 40)
    personalized_found = []
    for tag in sorted(all_tags):
        if tag in personalized_tags:
            usage_count = len(tag_usage[tag])
            print(f"  ✅ #{tag}# (used in {usage_count} templates)")
            personalized_found.append(tag)
    
    print(f"\n🔄 DYNAMIC TAGS (Generated at Runtime):")
    print("-" * 40)
    dynamic_found = []
    for tag in sorted(all_tags):
        if tag in dynamic_tags:
            usage_count = len(tag_usage[tag])
            print(f"  🔄 #{tag}# (used in {usage_count} templates)")
            dynamic_found.append(tag)
    
    print(f"\n⚙️ SMTP CONFIGURATION TAGS:")
    print("-" * 40)
    smtp_found = []
    for tag in sorted(all_tags):
        if tag in smtp_tags:
            usage_count = len(tag_usage[tag])
            print(f"  ⚙️ #{tag}# (used in {usage_count} templates)")
            smtp_found.append(tag)
    
    print(f"\n🔧 SYSTEM TAGS (Internal Variables):")
    print("-" * 40)
    system_found = []
    for tag in sorted(all_tags):
        if tag in system_tags:
            usage_count = len(tag_usage[tag])
            print(f"  🔧 #{tag}# (used in {usage_count} templates)")
            system_found.append(tag)
    
    print(f"\n❓ UNCATEGORIZED TAGS:")
    print("-" * 40)
    uncategorized = []
    for tag in sorted(all_tags):
        if tag not in personalized_tags and tag not in dynamic_tags and tag not in smtp_tags and tag not in system_tags:
            usage_count = len(tag_usage[tag])
            print(f"  ❓ #{tag}# (used in {usage_count} templates)")
            uncategorized.append(tag)
    
    # Summary
    print(f"\n📈 SUMMARY:")
    print("=" * 60)
    print(f"✅ Personalized tags: {len(personalized_found)}")
    print(f"🔄 Dynamic tags: {len(dynamic_found)}")
    print(f"⚙️ SMTP tags: {len(smtp_found)}")
    print(f"🔧 System tags: {len(system_found)}")
    print(f"❓ Uncategorized: {len(uncategorized)}")
    print(f"📊 Total: {len(all_tags)}")
    
    # Show which tags are replaced by personalized data
    print(f"\n💡 PERSONALIZED DATA REPLACEMENT:")
    print("=" * 60)
    print("These tags are replaced with personalized data from CSV:")
    for tag in personalized_found:
        print(f"  • #{tag}# → Personalized value from CSV")
    
    print(f"\n🔄 DYNAMIC GENERATION:")
    print("=" * 60)
    print("These tags are generated dynamically at runtime:")
    for tag in dynamic_found:
        print(f"  • #{tag}# → Generated value")
    
    print(f"\n⚙️ SMTP CONFIGURATION:")
    print("=" * 60)
    print("These tags use SMTP configuration values:")
    for tag in smtp_found:
        print(f"  • #{tag}# → SMTP config value")

if __name__ == "__main__":
    print("🔍 TEMPLATE TAG ANALYZER")
    print("=" * 60)
    print("Analyzing all tags in templates and categorizing them")
    print()
    
    analyze_all_tags()
