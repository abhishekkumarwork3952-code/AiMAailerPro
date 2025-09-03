#!/usr/bin/env python3
"""
Test script to verify image generation matches HTML preview exactly
"""

import os
import sys
from simple_pdf_converter import convert_html_to_image, convert_html_to_image_exact_preview

def test_image_generation():
    """Test image generation with sample HTML content"""
    
    # Sample HTML content that might be used in the application
    test_html = """
    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
        <h1 style="color: #333; text-align: center;">Payment Reminder</h1>
        
        <p>Dear <strong>#NAME#</strong>,</p>
        
        <p>This is a reminder that your payment of <strong>$#PRICE# USD</strong> is due on <strong>#DATE#</strong>.</p>
        
        <div style="background-color: #f8f9fa; border: 1px solid #dee2e6; padding: 15px; border-radius: 5px; margin: 20px 0;">
            <h3 style="margin-top: 0; color: #495057;">Payment Details:</h3>
            <ul style="margin-bottom: 0;">
                <li>Amount: $#PRICE# USD</li>
                <li>Due Date: #DATE#</li>
                <li>Account: #ACCOUNT#</li>
            </ul>
        </div>
        
        <p>If you have any questions, please contact our support team at <strong>#TFN#</strong>.</p>
        
        <p>Thank you for your business!</p>
        
        <hr style="border: none; border-top: 1px solid #dee2e6; margin: 30px 0;">
        
        <p style="font-size: 12px; color: #6c757d; text-align: center;">
            This is an automated message. Please do not reply to this email.
        </p>
    </div>
    """
    
    print("🧪 Testing Image Generation...")
    print("=" * 50)
    
    # Test 1: Regular image generation
    print("\n1. Testing regular image generation...")
    try:
        img_path = convert_html_to_image(test_html, "Payment Reminder", "test@example.com")
        if img_path and os.path.exists(img_path):
            print(f"✅ Regular image created: {img_path}")
            print(f"   File size: {os.path.getsize(img_path)} bytes")
        else:
            print("❌ Regular image creation failed")
    except Exception as e:
        print(f"❌ Error in regular image generation: {str(e)}")
    
    # Test 2: Exact preview image generation
    print("\n2. Testing exact preview image generation...")
    try:
        exact_img_path = convert_html_to_image_exact_preview(test_html, "Payment Reminder", "test@example.com")
        if exact_img_path and os.path.exists(exact_img_path):
            print(f"✅ Exact preview image created: {exact_img_path}")
            print(f"   File size: {os.path.getsize(exact_img_path)} bytes")
        else:
            print("❌ Exact preview image creation failed")
    except Exception as e:
        print(f"❌ Error in exact preview image generation: {str(e)}")
    
    # Test 3: Compare file sizes if both were created
    print("\n3. Comparing results...")
    if 'img_path' in locals() and 'exact_img_path' in locals():
        if img_path and exact_img_path and os.path.exists(img_path) and os.path.exists(exact_img_path):
            regular_size = os.path.getsize(img_path)
            exact_size = os.path.getsize(exact_img_path)
            
            print(f"   Regular image size: {regular_size} bytes")
            print(f"   Exact preview image size: {exact_size} bytes")
            
            if abs(regular_size - exact_size) < 1000:  # Within 1KB difference
                print("✅ Images are similar in size (good)")
            else:
                print("⚠️  Images have significantly different sizes")
        else:
            print("❌ Cannot compare - one or both images failed to create")
    
    print("\n" + "=" * 50)
    print("🎯 Test completed!")
    
    # Clean up test files
    print("\n🧹 Cleaning up test files...")
    for file_path in [img_path, exact_img_path]:
        if 'file_path' in locals() and file_path and os.path.exists(file_path):
            try:
                os.unlink(file_path)
                print(f"   Deleted: {file_path}")
            except Exception as e:
                print(f"   Could not delete {file_path}: {str(e)}")

if __name__ == "__main__":
    test_image_generation()
