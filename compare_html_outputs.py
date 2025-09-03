#!/usr/bin/env python3
"""
Compare HTML preview vs generated image attachment
"""

import os
import sys
import webbrowser
from simple_pdf_converter import convert_html_to_image

def create_html_preview_file(html_content, filename):
    """Create HTML file for preview"""
    preview_html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>HTML Preview - {filename}</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }}
        .preview-container {{
            max-width: 800px;
            margin: 0 auto;
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        .preview-title {{
            color: #0070ba;
            text-align: center;
            margin-bottom: 20px;
            font-size: 24px;
        }}
        .comparison {{
            display: flex;
            gap: 20px;
            margin-top: 20px;
        }}
        .preview-section, .attachment-section {{
            flex: 1;
            border: 2px solid #ddd;
            border-radius: 8px;
            padding: 15px;
        }}
        .preview-section {{
            border-color: #28a745;
        }}
        .attachment-section {{
            border-color: #dc3545;
        }}
        .section-title {{
            font-weight: bold;
            margin-bottom: 10px;
            text-align: center;
        }}
        .preview-section .section-title {{
            color: #28a745;
        }}
        .attachment-section .section-title {{
            color: #dc3545;
        }}
        img {{
            max-width: 100%;
            height: auto;
            border: 1px solid #ddd;
            border-radius: 4px;
        }}
    </style>
</head>
<body>
    <div class="preview-container">
        <h1 class="preview-title">HTML Preview vs Generated Image Comparison</h1>
        
        <div class="comparison">
            <div class="preview-section">
                <div class="section-title">📱 HTML Preview (Original)</div>
                <div style="border: 1px solid #ddd; padding: 10px; border-radius: 4px;">
                    {html_content}
                </div>
            </div>
            
            <div class="attachment-section">
                <div class="section-title">📎 Generated Image Attachment</div>
                <div id="attachment-image">
                    <p>Image will be loaded here after generation...</p>
                </div>
            </div>
        </div>
        
        <div style="margin-top: 20px; text-align: center;">
            <p><strong>Instructions:</strong></p>
            <p>1. Left side shows the original HTML preview</p>
            <p>2. Right side shows the generated image attachment</p>
            <p>3. Compare styling, colors, layout, and formatting</p>
        </div>
    </div>
</body>
</html>
"""
    
    filepath = f"preview_{filename}.html"
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(preview_html)
    return filepath

def compare_html_outputs():
    """Compare HTML preview vs generated image for different templates"""
    
    # Template 1: Modern Business Card
    business_card_html = """
    <div style="max-width: 400px; margin: 0 auto; font-family: 'Segoe UI', Arial, sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; border-radius: 15px; box-shadow: 0 10px 30px rgba(0,0,0,0.3);">
        <div style="text-align: center; margin-bottom: 25px;">
            <div style="width: 80px; height: 80px; background: rgba(255,255,255,0.2); border-radius: 50%; margin: 0 auto 15px; display: flex; align-items: center; justify-content: center; font-size: 32px; font-weight: bold;">JD</div>
            <h1 style="margin: 0; font-size: 28px; font-weight: 300;">John Doe</h1>
            <p style="margin: 5px 0; font-size: 16px; opacity: 0.9;">Senior Software Engineer</p>
        </div>
        
        <div style="background: rgba(255,255,255,0.1); padding: 20px; border-radius: 10px; margin-bottom: 20px;">
            <div style="display: flex; align-items: center; margin-bottom: 10px;">
                <span style="margin-right: 10px;">📧</span>
                <span>john.doe@company.com</span>
            </div>
            <div style="display: flex; align-items: center; margin-bottom: 10px;">
                <span style="margin-right: 10px;">📱</span>
                <span>+1 (555) 123-4567</span>
            </div>
            <div style="display: flex; align-items: center;">
                <span style="margin-right: 10px;">🌐</span>
                <span>www.johndoe.dev</span>
            </div>
        </div>
        
        <div style="text-align: center;">
            <button style="background: rgba(255,255,255,0.2); color: white; border: 2px solid rgba(255,255,255,0.3); padding: 12px 25px; border-radius: 25px; font-size: 14px; cursor: pointer; margin: 0 5px;">View Portfolio</button>
            <button style="background: rgba(255,255,255,0.2); color: white; border: 2px solid rgba(255,255,255,0.3); padding: 12px 25px; border-radius: 25px; font-size: 14px; cursor: pointer; margin: 0 5px;">Contact Me</button>
        </div>
    </div>
    """
    
    # Template 2: E-commerce Product Card
    product_card_html = """
    <div style="max-width: 350px; margin: 0 auto; font-family: 'Segoe UI', Arial, sans-serif; background: white; border-radius: 12px; box-shadow: 0 5px 20px rgba(0,0,0,0.1); overflow: hidden;">
        <div style="background: linear-gradient(45deg, #ff6b6b, #ee5a24); height: 200px; display: flex; align-items: center; justify-content: center; color: white; font-size: 48px;">
            📱
        </div>
        
        <div style="padding: 20px;">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
                <h2 style="margin: 0; color: #2c3e50; font-size: 20px;">iPhone 15 Pro</h2>
                <span style="background: #e74c3c; color: white; padding: 4px 8px; border-radius: 12px; font-size: 12px; font-weight: bold;">NEW</span>
            </div>
            
            <p style="color: #7f8c8d; margin: 10px 0; font-size: 14px;">Latest iPhone with advanced camera system and A17 Pro chip</p>
            
            <div style="display: flex; align-items: center; margin-bottom: 15px;">
                <div style="color: #f39c12; font-size: 16px;">
                    ⭐⭐⭐⭐⭐
                </div>
                <span style="color: #7f8c8d; margin-left: 8px; font-size: 14px;">(4.8/5)</span>
            </div>
            
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
                <div>
                    <span style="color: #e74c3c; font-size: 24px; font-weight: bold;">$999</span>
                    <span style="color: #95a5a6; text-decoration: line-through; margin-left: 8px;">$1,199</span>
                </div>
                <span style="color: #27ae60; font-size: 14px; font-weight: bold;">Save $200</span>
            </div>
            
            <div style="display: flex; gap: 10px;">
                <button style="flex: 1; background: #3498db; color: white; border: none; padding: 12px; border-radius: 8px; font-size: 14px; font-weight: bold; cursor: pointer;">Add to Cart</button>
                <button style="flex: 1; background: #2ecc71; color: white; border: none; padding: 12px; border-radius: 8px; font-size: 14px; font-weight: bold; cursor: pointer;">Buy Now</button>
            </div>
            
            <div style="margin-top: 15px; padding: 10px; background: #f8f9fa; border-radius: 6px; font-size: 12px; color: #7f8c8d;">
                <div>🚚 Free shipping</div>
                <div>🔄 30-day return</div>
                <div>🛡️ 1-year warranty</div>
            </div>
        </div>
    </div>
    """
    
    templates = [
        ("Business Card", business_card_html),
        ("Product Card", product_card_html)
    ]
    
    print("🔍 Comparing HTML Preview vs Generated Image...")
    print("=" * 60)
    
    for template_name, html_content in templates:
        print(f"\n📋 Testing: {template_name}")
        print("-" * 40)
        
        # Generate image
        try:
            img_path = convert_html_to_image(html_content, template_name, "test@example.com")
            if img_path and os.path.exists(img_path):
                print(f"✅ Image generated: {img_path}")
                
                # Create HTML preview file
                preview_file = create_html_preview_file(html_content, template_name.lower().replace(" ", "_"))
                print(f"✅ Preview file created: {preview_file}")
                
                # Open preview in browser
                try:
                    webbrowser.open(f'file://{os.path.abspath(preview_file)}')
                    print(f"🌐 Preview opened in browser")
                except:
                    print(f"📁 Preview file location: {os.path.abspath(preview_file)}")
                
                print(f"📊 File sizes:")
                print(f"   - HTML Preview: {os.path.getsize(preview_file)} bytes")
                print(f"   - Generated Image: {os.path.getsize(img_path)} bytes")
                
                print(f"\n🔍 Comparison Instructions:")
                print(f"   1. Browser mein HTML preview dekhein")
                print(f"   2. Generated image file check karein: {img_path}")
                print(f"   3. Styling, colors, layout compare karein")
                print(f"   4. Differences note karein")
                
            else:
                print(f"❌ Image generation failed for {template_name}")
                
        except Exception as e:
            print(f"❌ Error in {template_name}: {str(e)}")
    
    print("\n" + "=" * 60)
    print("🎯 COMPARISON COMPLETE!")
    print("=" * 60)
    print("📋 Next Steps:")
    print("   1. Browser mein HTML previews check karein")
    print("   2. Generated images compare karein")
    print("   3. Differences report karein")
    print("   4. Improvements suggest karein")

if __name__ == "__main__":
    compare_html_outputs()
