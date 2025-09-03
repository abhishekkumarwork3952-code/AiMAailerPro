#!/usr/bin/env python3
"""
Comprehensive test script for all HTML types
"""

import os
import sys
from simple_pdf_converter import convert_html_to_image

def test_all_html_types():
    """Test image generation with different types of HTML content"""
    
    # Test 1: Invoice
    invoice_html = """
    <div class="email-container" style="max-width: 600px; margin: 20px auto; background: #ffffff; padding: 20px; border-radius: 8px; box-shadow: 0 0 10px rgba(0,0,0,0.1);">
        <h1>Invoice</h1>
        <p>Your invoice has been paid for <strong>$689.76 USD</strong>.</p>
        <div class="invoice-details" style="background-color: #f8f9fa; padding: 15px; border-radius: 5px;">
            <p><strong>Product:</strong> Norton Antivirus 360</p>
            <p><strong>Amount:</strong> $689.76 USD</p>
        </div>
        <div class="alert" style="background-color: #fff3cd; padding: 15px; border-radius: 5px;">
            <p><strong>Alert:</strong> Contact +1 (888) 653-4650</p>
        </div>
    </div>
    """
    
    # Test 2: Receipt
    receipt_html = """
    <div class="receipt" style="width: 300px; border: 1px solid #000; padding: 15px; border-radius: 8px;">
        <h2 style="text-align: center;">Store Receipt</h2>
        <div class="info">Date: 29-Aug-2025</div>
        <div class="info">Receipt #: 12345</div>
        <table style="width: 100%; border-collapse: collapse;">
            <tr><th>Item</th><th>Qty</th><th>Price</th></tr>
            <tr><td>Product A</td><td>2</td><td>₹200</td></tr>
        </table>
        <div class="total" style="text-align: right;">Total: ₹650</div>
    </div>
    """
    
    # Test 3: Newsletter
    newsletter_html = """
    <div style="max-width: 600px; margin: 0 auto; font-family: Arial, sans-serif;">
        <h1 style="color: #0070ba; text-align: center;">Weekly Newsletter</h1>
        <div style="background-color: #f8f9fa; padding: 20px; border-radius: 8px;">
            <h2 style="color: #333;">Latest Updates</h2>
            <p>Here are the latest updates from our team.</p>
            <ul>
                <li>New feature released</li>
                <li>Bug fixes implemented</li>
                <li>Performance improvements</li>
            </ul>
        </div>
        <div style="text-align: center; margin-top: 20px;">
            <a href="#" style="background-color: #0070ba; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">Read More</a>
        </div>
    </div>
    """
    
    # Test 4: Simple Text
    simple_html = """
    <div style="font-family: Arial, sans-serif; padding: 20px;">
        <h1>Simple Email</h1>
        <p>This is a <strong>simple email</strong> with <em>basic formatting</em>.</p>
        <p>It contains:</p>
        <ul>
            <li>Bold text</li>
            <li>Italic text</li>
            <li>Lists</li>
        </ul>
    </div>
    """
    
    # Test 5: Complex Layout
    complex_html = """
    <div style="max-width: 800px; margin: 0 auto; font-family: Arial, sans-serif;">
        <header style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; border-radius: 8px 8px 0 0;">
            <h1>Complex Layout</h1>
            <p>This demonstrates complex CSS styling</p>
        </header>
        
        <div style="display: flex; gap: 20px; padding: 20px; background: #f8f9fa;">
            <div style="flex: 1; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1);">
                <h3 style="color: #0070ba;">Left Column</h3>
                <p>This is the left column content.</p>
                <button style="background: #28a745; color: white; border: none; padding: 10px 20px; border-radius: 5px; cursor: pointer;">Success Button</button>
            </div>
            
            <div style="flex: 1; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1);">
                <h3 style="color: #dc3545;">Right Column</h3>
                <p>This is the right column content.</p>
                <button style="background: #dc3545; color: white; border: none; padding: 10px 20px; border-radius: 5px; cursor: pointer;">Danger Button</button>
            </div>
        </div>
        
        <footer style="background: #333; color: white; padding: 20px; text-align: center; border-radius: 0 0 8px 8px;">
            <p>Footer content with dark background</p>
        </footer>
    </div>
    """
    
    tests = [
        ("Invoice", invoice_html),
        ("Store Receipt", receipt_html),
        ("Newsletter", newsletter_html),
        ("Simple Text", simple_html),
        ("Complex Layout", complex_html)
    ]
    
    print("🧪 Testing All HTML Types...")
    print("=" * 60)
    
    results = []
    
    for test_name, html_content in tests:
        print(f"\n📋 Testing: {test_name}")
        print("-" * 40)
        
        try:
            img_path = convert_html_to_image(html_content, test_name, "test@example.com")
            if img_path and os.path.exists(img_path):
                file_size = os.path.getsize(img_path)
                print(f"✅ {test_name} image created successfully")
                print(f"   📁 Path: {img_path}")
                print(f"   📊 Size: {file_size} bytes")
                results.append((test_name, True, file_size, img_path))
            else:
                print(f"❌ {test_name} image creation failed")
                results.append((test_name, False, 0, None))
        except Exception as e:
            print(f"❌ Error in {test_name}: {str(e)}")
            results.append((test_name, False, 0, None))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    
    successful = 0
    total_size = 0
    
    for test_name, success, file_size, img_path in results:
        status = "✅ PASS" if success else "❌ FAIL"
        size_info = f"{file_size} bytes" if success else "N/A"
        print(f"{status} {test_name:<20} {size_info}")
        
        if success:
            successful += 1
            total_size += file_size
    
    print("-" * 60)
    print(f"🎯 Success Rate: {successful}/{len(tests)} ({successful/len(tests)*100:.1f}%)")
    print(f"📊 Total Size: {total_size} bytes")
    
    if successful == len(tests):
        print("🎉 ALL TESTS PASSED! Universal HTML support confirmed!")
    else:
        print("⚠️  Some tests failed. Check individual results above.")
    
    return results

if __name__ == "__main__":
    test_all_html_types()
