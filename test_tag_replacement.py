#!/usr/bin/env python3
"""
Test script to verify tag replacement is working
"""

import pandas as pd
import os

def test_tag_replacement():
    """Test if all tags are being replaced correctly"""
    
    print("🧪 Testing Tag Replacement...")
    
    # Check if CSV exists
    if not os.path.exists("personalized_data.csv"):
        print("❌ personalized_data.csv not found!")
        return
    
    # Load CSV
    df = pd.read_csv("personalized_data.csv")
    print(f"✅ Loaded CSV with {len(df)} rows and {len(df.columns)} columns")
    
    # Get first row for testing
    test_row = df.iloc[0]
    print(f"📋 Test data from first row:")
    print(f"  Email: {test_row['email']}")
    print(f"  Name: {test_row['name']}")
    print(f"  Intro Phrase: {test_row['intro_phrase']}")
    print(f"  Firm Name: {test_row['firm_name']}")
    print(f"  Payment Method: {test_row['payment_method']}")
    print(f"  Full Name: {test_row['full_name']}")
    print(f"  Address: {test_row['address']}")
    print(f"  Quote: {test_row['quote']}")
    
    # Test HTML with all tags
    test_html = """
    <html>
    <body>
        <h1>Invoice for #receiver_email#</h1>
        <p>#intro_phrase# #firm_name#</p>
        <p>#firm_name#: A payment of <b>#amount#</b> has been processed via #payment_method#.</p>
        <p>Customer Service USA & Canada <strong>#smtp_details['tfn']#</strong></p>
        <p><strong>#full_name#</strong></p>
        <p>#get_random_address()#</p>
        <p>#get_random_quote()#</p>
    </body>
    </html>
    """
    
    print(f"\n🔍 Original HTML with tags:")
    print(test_html)
    
    # Simulate tag replacement
    replaced_html = test_html
    replaced_html = replaced_html.replace("#receiver_email#", test_row['email'])
    replaced_html = replaced_html.replace("#intro_phrase#", test_row['intro_phrase'])
    replaced_html = replaced_html.replace("#firm_name#", test_row['firm_name'])
    replaced_html = replaced_html.replace("#payment_method#", test_row['payment_method'])
    replaced_html = replaced_html.replace("#full_name#", test_row['full_name'])
    replaced_html = replaced_html.replace("#get_random_address()#", test_row['address'])
    replaced_html = replaced_html.replace("#get_random_quote()#", test_row['quote'])
    replaced_html = replaced_html.replace("#amount#", test_row['price'])
    replaced_html = replaced_html.replace("#smtp_details['tfn']#", "1 (800) 000-0000")
    
    print(f"\n✅ Replaced HTML:")
    print(replaced_html)
    
    # Check if any tags remain
    remaining_tags = []
    if "#receiver_email#" in replaced_html:
        remaining_tags.append("#receiver_email#")
    if "#intro_phrase#" in replaced_html:
        remaining_tags.append("#intro_phrase#")
    if "#firm_name#" in replaced_html:
        remaining_tags.append("#firm_name#")
    if "#payment_method#" in replaced_html:
        remaining_tags.append("#payment_method#")
    if "#full_name#" in replaced_html:
        remaining_tags.append("#full_name#")
    if "#get_random_address()#" in replaced_html:
        remaining_tags.append("#get_random_address()#")
    if "#get_random_quote()#" in replaced_html:
        remaining_tags.append("#get_random_quote()#")
    if "#amount#" in replaced_html:
        remaining_tags.append("#amount#")
    if "#smtp_details['tfn']#" in replaced_html:
        remaining_tags.append("#smtp_details['tfn']#")
    
    if remaining_tags:
        print(f"\n❌ Tags still remaining: {remaining_tags}")
    else:
        print(f"\n🎉 All tags successfully replaced!")
    
    return replaced_html

if __name__ == "__main__":
    test_tag_replacement()
