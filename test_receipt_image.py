#!/usr/bin/env python3
"""
Test script specifically for testing receipt image generation
"""

import os
import sys
from simple_pdf_converter import convert_html_to_image

def test_receipt_image():
    """Test image generation with actual receipt HTML content"""
    
    # Actual receipt HTML content from the application
    receipt_html = """
    <div class="receipt" style="width: 300px; border: 1px solid #000; padding: 15px; border-radius: 8px;">
        <h2 style="text-align: center; margin-bottom: 10px;">Receipt</h2>
        <h2 style="text-align: center; margin-bottom: 10px;">Store Receipt</h2>
        
        <div class="info" style="margin-bottom: 10px; font-size: 14px;">
            Date: 29-Aug-2025
        </div>
        <div class="info" style="margin-bottom: 10px; font-size: 14px;">
            Receipt #: 12345
        </div>
        <div class="info" style="margin-bottom: 10px; font-size: 14px;">
            Customer: John Doe
        </div>
        
        <table style="width: 100%; border-collapse: collapse; margin-bottom: 10px;">
            <tr>
                <th style="border-bottom: 1px dashed #000; padding: 5px; text-align: left; font-size: 14px;">Item</th>
                <th style="border-bottom: 1px dashed #000; padding: 5px; text-align: left; font-size: 14px;">Qty</th>
                <th style="border-bottom: 1px dashed #000; padding: 5px; text-align: left; font-size: 14px;">Price</th>
            </tr>
            <tr>
                <td style="border-bottom: 1px dashed #000; padding: 5px; text-align: left; font-size: 14px;">Product A</td>
                <td style="border-bottom: 1px dashed #000; padding: 5px; text-align: left; font-size: 14px;">2</td>
                <td style="border-bottom: 1px dashed #000; padding: 5px; text-align: left; font-size: 14px;">₹200</td>
            </tr>
            <tr>
                <td style="border-bottom: 1px dashed #000; padding: 5px; text-align: left; font-size: 14px;">Product B</td>
                <td style="border-bottom: 1px dashed #000; padding: 5px; text-align: left; font-size: 14px;">1</td>
                <td style="border-bottom: 1px dashed #000; padding: 5px; text-align: left; font-size: 14px;">₹150</td>
            </tr>
            <tr>
                <td style="border-bottom: 1px dashed #000; padding: 5px; text-align: left; font-size: 14px;">Product C</td>
                <td style="border-bottom: 1px dashed #000; padding: 5px; text-align: left; font-size: 14px;">3</td>
                <td style="border-bottom: 1px dashed #000; padding: 5px; text-align: left; font-size: 14px;">₹300</td>
            </tr>
        </table>
        
        <div class="total" style="text-align: right;">
            Total: ₹650
        </div>
        
        <div style="text-align: center; margin-top: 15px;">
            Thank you for shopping with us!
        </div>
    </div>
    """
    
    print("🧪 Testing Receipt Image Generation...")
    print("=" * 60)
    
    # Test receipt image generation
    print("\n📋 Testing receipt image generation...")
    try:
        img_path = convert_html_to_image(receipt_html, "Elizabeth", "abhishekkumar008852@gmail.com")
        if img_path and os.path.exists(img_path):
            print(f"✅ Receipt image created: {img_path}")
            print(f"   File size: {os.path.getsize(img_path)} bytes")
            
            # Keep the file for inspection
            print(f"   📁 Image saved for inspection: {img_path}")
            print("   🔍 Please check the generated image to see if it matches the preview")
            
            return img_path
        else:
            print("❌ Receipt image creation failed")
            return None
    except Exception as e:
        print(f"❌ Error in receipt image generation: {str(e)}")
        return None
    
    print("\n" + "=" * 60)
    print("🎯 Receipt test completed!")

if __name__ == "__main__":
    test_receipt_image()
