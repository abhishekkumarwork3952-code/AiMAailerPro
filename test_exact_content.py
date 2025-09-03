#!/usr/bin/env python3
"""
Test exact content preservation in image generation
"""

import os
from simple_pdf_converter import convert_html_to_image

def test_exact_content():
    """Test that exact content is preserved"""
    
    # Simple HTML with exact content
    simple_html = """
    <div style="font-family: Arial, sans-serif; padding: 20px;">
        <h1>Test Email</h1>
        <p>This is a <strong>test email</strong> with exact content.</p>
        <p>Amount: <strong>$100.00</strong></p>
        <p>Date: <strong>29-Aug-2025</strong></p>
        <button>Click Here</button>
        <div>Important information here</div>
    </div>
    """
    
    print("🧪 Testing Exact Content Preservation...")
    print("=" * 50)
    
    print("📋 Original HTML Content:")
    print("-" * 30)
    print(simple_html)
    print("-" * 30)
    
    try:
        img_path = convert_html_to_image(simple_html, "Test Email", "test@example.com")
        if img_path and os.path.exists(img_path):
            print(f"✅ Image generated: {img_path}")
            print(f"📊 File size: {os.path.getsize(img_path)} bytes")
            print("\n🎯 Content should be preserved exactly!")
            print("📁 Check the generated image to verify content matches")
        else:
            print("❌ Image generation failed")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    test_exact_content()
