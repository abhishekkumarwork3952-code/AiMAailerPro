#!/usr/bin/env python3
"""
Test script to verify email sending with proper tag replacement
"""

import os
import sys
import tempfile
import webbrowser

def test_email_sending():
    """Test email sending with tag replacement"""
    
    print("🧪 TESTING EMAIL SENDING WITH TAG REPLACEMENT")
    print("=" * 60)
    
    # Check if login.py exists
    if not os.path.exists("login.py"):
        print("❌ login.py not found!")
        return
    
    # Check if personalized_data.csv exists
    if not os.path.exists("personalized_data.csv"):
        print("❌ personalized_data.csv not found!")
        return
    
    print("✅ All required files found")
    
    # Create a test HTML template with all tags
    test_html = """
    <html>
    <head>
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; }
            .header { background: #007bff; color: white; padding: 20px; text-align: center; }
            .content { padding: 20px; }
            .footer { background: #f8f9fa; padding: 15px; text-align: center; }
        </style>
    </head>
    <body>
        <div class="header">
            <h1>Invoice for #receiver_email#</h1>
        </div>
        
        <div class="content">
            <p><strong>#intro_phrase# #firm_name#</strong></p>
            
            <p>#firm_name#: A payment of <b>#amount#</b> has been processed via #payment_method#.</p>
            
            <h3>Order Details:</h3>
            <table border="1" style="width: 100%; border-collapse: collapse;">
                <tr>
                    <td><strong>Order Value</strong></td>
                    <td><strong>#amount#</strong></td>
                </tr>
                <tr>
                    <td><strong>Order Date</strong></td>
                    <td><strong>#DATE#</strong></td>
                </tr>
                <tr>
                    <td><strong>Reference Number</strong></td>
                    <td><strong>PYPL#random.randint(100000, 999999)#</strong></td>
                </tr>
                <tr>
                    <td><strong>Description</strong></td>
                    <td><strong>Prepaid - #random.randint(1000, 9999)# Online e_Cards</strong></td>
                </tr>
            </table>
            
            <p><strong>Customer Service Representative:</strong></p>
            <p><strong>#full_name#</strong></p>
            <p><strong>#get_random_address()#</strong></p>
            <p><em>#get_random_quote()#</em></p>
        </div>
        
        <div class="footer">
            <p>Customer Service USA & Canada <strong>#smtp_details['tfn']#</strong></p>
            <p>Get in touch if you need to modify or cancel your order.</p>
        </div>
    </body>
    </html>
    """
    
    # Create temporary HTML file for preview
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.html', encoding='utf-8') as f:
        f.write(f"""
        <html>
        <head>
            <meta charset="utf-8">
            <title>Email Template Test</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .test-info {{ background: #e8f4fd; padding: 15px; border-radius: 5px; margin-bottom: 20px; }}
                .template {{ border: 2px solid #007bff; padding: 20px; border-radius: 5px; }}
            </style>
        </head>
        <body>
            <div class="test-info">
                <h2>🧪 Email Template Test</h2>
                <p><strong>Note:</strong> This shows the template with tags. In actual emails, these tags will be replaced with personalized data from CSV.</p>
                <p><strong>Available Tags:</strong> #receiver_email#, #intro_phrase#, #firm_name#, #amount#, #payment_method#, #full_name#, #get_random_address()#, #get_random_quote()#, #smtp_details['tfn']#, #DATE#, #NAME#, #PRICE#, #TFN#, #EMAIL#</p>
            </div>
            
            <div class="template">
                {test_html}
            </div>
        </body>
        </html>
        """)
        preview_file = f.name
    
    print(f"✅ Created test template preview: {preview_file}")
    
    # Open preview in browser
    try:
        webbrowser.open(f'file://{preview_file}')
        print("✅ Opened template preview in browser")
    except Exception as e:
        print(f"⚠️ Could not open browser: {str(e)}")
    
    print("\n📋 NEXT STEPS:")
    print("1. Open AI Mailer Pro (login.py)")
    print("2. Go to CUSTOM HTML tab")
    print("3. Copy the template HTML above into the HTML field")
    print("4. Select 'PDF Attachment' or 'Image Attachment'")
    print("5. Configure SMTP settings")
    print("6. Send test email")
    print("7. Check if tags are properly replaced in the generated PDF/image")
    
    print("\n🎯 EXPECTED RESULT:")
    print("- All #tags# should be replaced with actual data from personalized_data.csv")
    print("- No raw tags should appear in the final email")
    print("- PDF/image should show personalized content")
    
    return test_html

if __name__ == "__main__":
    test_email_sending()
