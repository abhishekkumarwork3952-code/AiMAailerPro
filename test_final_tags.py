#!/usr/bin/env python3
"""
Final test script to verify all tags are being replaced correctly
"""

import pandas as pd
import os
import random
import datetime

def test_final_tag_replacement():
    """Test if all tags are being replaced correctly"""
    
    print("🧪 FINAL TAG REPLACEMENT TEST")
    print("=" * 60)
    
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
    print(f"  Price: {test_row['price']}")
    
    # Test HTML with ALL possible tags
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
        <p>Hello #NAME#, your payment of #PRICE# is due on #DATE#.</p>
        <p>Contact #TFN# for support.</p>
        <p>Email: #EMAIL#</p>
    </body>
    </html>
    """
    
    print(f"\n🔍 Original HTML with tags:")
    print(test_html)
    
    # Simulate tag replacement (same logic as in login.py)
    replaced_html = test_html
    
    # Get values from CSV
    name = test_row.get('name', 'Unknown')
    price = test_row.get('price', '$0.00')
    date = datetime.datetime.now().strftime("%B %d, %Y %I:%M %p")
    intro_phrase = test_row.get('intro_phrase', 'Thank you for choosing')
    firm_name = test_row.get('firm_name', 'Digital Payments LLC')
    payment_method = test_row.get('payment_method', 'PYPL ****1234')
    full_name = test_row.get('full_name', 'John Smith')
    address = test_row.get('address', '123 Main St, New York, NY 10001')
    quote = test_row.get('quote', 'Your only limit is your mind.')
    tfn_val = "1 (800) 000-0000"
    recipient_email = test_row.get('email', 'test@example.com')
    
    # Replace ALL tags
    replaced_html = replaced_html.replace("#receiver_email#", recipient_email)
    replaced_html = replaced_html.replace("#intro_phrase#", intro_phrase)
    replaced_html = replaced_html.replace("#firm_name#", firm_name)
    replaced_html = replaced_html.replace("#payment_method#", payment_method)
    replaced_html = replaced_html.replace("#full_name#", full_name)
    replaced_html = replaced_html.replace("#get_random_address()#", address)
    replaced_html = replaced_html.replace("#get_random_quote()#", quote)
    replaced_html = replaced_html.replace("#amount#", price)
    replaced_html = replaced_html.replace("#smtp_details['tfn']#", tfn_val)
    
    # Replace standard tags
    replaced_html = replaced_html.replace("#NAME#", name)
    replaced_html = replaced_html.replace("#name#", name)
    replaced_html = replaced_html.replace("#Name#", name)
    replaced_html = replaced_html.replace("#DATE#", date)
    replaced_html = replaced_html.replace("#date#", date)
    replaced_html = replaced_html.replace("#Date#", date)
    replaced_html = replaced_html.replace("#PRICE#", price)
    replaced_html = replaced_html.replace("#price#", price)
    replaced_html = replaced_html.replace("#Price#", price)
    replaced_html = replaced_html.replace("#TFN#", tfn_val)
    replaced_html = replaced_html.replace("#tfn#", tfn_val)
    replaced_html = replaced_html.replace("#Tfn#", tfn_val)
    replaced_html = replaced_html.replace("#EMAIL#", recipient_email)
    replaced_html = replaced_html.replace("#email#", recipient_email)
    replaced_html = replaced_html.replace("#Email#", recipient_email)
    
    print(f"\n✅ Replaced HTML:")
    print(replaced_html)
    
    # Check if any tags remain
    remaining_tags = []
    all_possible_tags = [
        "#receiver_email#", "#intro_phrase#", "#firm_name#", "#payment_method#", 
        "#full_name#", "#get_random_address()#", "#get_random_quote()#", "#amount#", 
        "#smtp_details['tfn']#", "#NAME#", "#name#", "#Name#", "#DATE#", "#date#", 
        "#Date#", "#PRICE#", "#price#", "#Price#", "#TFN#", "#tfn#", "#Tfn#", 
        "#EMAIL#", "#email#", "#Email#"
    ]
    
    for tag in all_possible_tags:
        if tag in replaced_html:
            remaining_tags.append(tag)
    
    if remaining_tags:
        print(f"\n❌ Tags still remaining: {remaining_tags}")
        print(f"❌ Total tags remaining: {len(remaining_tags)}")
    else:
        print(f"\n🎉 ALL TAGS SUCCESSFULLY REPLACED!")
        print(f"✅ No tags remaining in the HTML")
    
    # Test with multiple random rows
    print(f"\n🔄 Testing with 3 random rows from CSV...")
    for i in range(3):
        random_row = df.sample(n=1).iloc[0]
        test_email = random_row.get('email', 'test@example.com')
        
        # Create simple test HTML
        simple_html = f"Hello #NAME#, your payment of #PRICE# is due. Contact #TFN#."
        
        # Replace tags
        result = simple_html.replace("#NAME#", random_row.get('name', 'Unknown'))
        result = result.replace("#PRICE#", random_row.get('price', '$0.00'))
        result = result.replace("#TFN#", "1 (800) 000-0000")
        
        print(f"  Row {i+1}: {result}")
    
    print(f"\n🎯 TEST COMPLETE!")
    return replaced_html

if __name__ == "__main__":
    test_final_tag_replacement()
