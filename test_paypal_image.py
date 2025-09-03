#!/usr/bin/env python3
"""
Test script for PayPal invoice image generation
"""

import os
import sys
from simple_pdf_converter import convert_html_to_image

def test_invoice_image():
    """Test image generation with invoice HTML content"""
    
    # Invoice HTML content from the application
    invoice_html = """
    <div class="email-container" style="max-width: 600px; margin: 20px auto; background: #ffffff; padding: 20px; border-radius: 8px; box-shadow: 0 0 10px rgba(0,0,0,0.1);">
        <div class="header" style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 20px;">
            <div class="header-text" style="max-width: 200px; height: auto;">
                Invoice Header
            </div>
        </div>
        
        <h1>Here's your invoice</h1>
        
        <p>Your invoice has been paid for <strong>$689.76 USD</strong>.</p>
        
        <p>To modify or cancel your order, call us at <strong>+1 (888) 653-4650</strong></p>
        
        <div class="invoice-details" style="background-color: #f8f9fa; padding: 15px; border-radius: 5px; margin: 15px 0;">
            <p><strong>Product Description:</strong> Norton Antivirus 360 (2 years premium bundle)</p>
            <p><strong>Amount debited:</strong> $689.76 USD</p>
            <p><strong>Date:</strong> MARCH 07, 2025</p>
            <p><strong>Invoice number:</strong> PPNIV7629713JV</p>
            <p><strong>Description:</strong> Credit- Internal wallet transfer to Norton Internet 360-Licence</p>
        </div>
        
        <div class="alert" style="background-color: #fff3cd; border: 1px solid #ffeaa7; color: #856404; padding: 15px; border-radius: 5px; margin: 15px 0;">
            <p><strong>Alert:</strong> Please note that you have 24 hours to modify or cancel your request. For more information contact Customer Service Desk at <strong>+1 (888) 653-4650</strong> USA & Canada.</p>
        </div>
    </div>
    """
    
    print("🧪 Testing Invoice Image Generation...")
    print("=" * 60)
    
    # Test invoice image generation
    print("\n📋 Testing invoice image generation...")
    try:
        img_path = convert_html_to_image(invoice_html, "Invoice", "test@example.com")
        if img_path and os.path.exists(img_path):
            print(f"✅ Invoice image created: {img_path}")
            print(f"   File size: {os.path.getsize(img_path)} bytes")
            
            # Keep the file for inspection
            print(f"   📁 Image saved for inspection: {img_path}")
            print("   🔍 Please check the generated image to see if it matches the preview")
            
            return img_path
        else:
            print("❌ Invoice image creation failed")
            return None
    except Exception as e:
        print(f"❌ Error in invoice image generation: {str(e)}")
        return None
    
    print("\n" + "=" * 60)
    print("🎯 Invoice test completed!")

if __name__ == "__main__":
    test_invoice_image()
