#!/usr/bin/env python3
"""
Enhanced PDF and Image Converter - Uses wkhtmltopdf for better HTML rendering
"""

import os
import tempfile
import re
import subprocess
import sys
from datetime import datetime

# Try to import pdfkit for wkhtmltopdf
try:
    import pdfkit
    PDFKIT_AVAILABLE = True
except ImportError:
    PDFKIT_AVAILABLE = False
    print("pdfkit not available - PDF generation will be disabled")

# Try to import Playwright for modern HTML rendering
try:
    from playwright.sync_api import sync_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    print("playwright not available - modern HTML rendering will be disabled")

# Try to import PIL for basic image creation
try:
    from PIL import Image, ImageDraw, ImageFont
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("PIL/Pillow not available - basic image features will be disabled")

def find_wkhtmltopdf():
    """Find wkhtmltopdf executable"""
    possible_paths = [
        'wkhtmltopdf',  # If in PATH
        'wkhtmltopdf.exe',  # Windows
        r'C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe',
        r'C:\Program Files (x86)\wkhtmltopdf\bin\wkhtmltopdf.exe',
        '/usr/local/bin/wkhtmltopdf',  # Linux/Mac
        '/usr/bin/wkhtmltopdf',
        '/opt/homebrew/bin/wkhtmltopdf',  # Mac with Homebrew
    ]
    
    for path in possible_paths:
        try:
            result = subprocess.run([path, '--version'], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                print(f"✅ Found wkhtmltopdf at: {path}")
                return path
        except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
            continue
    
    print("❌ wkhtmltopdf not found")
    return None

def find_wkhtmltoimage():
    """Find wkhtmltoimage executable"""
    possible_paths = [
        'wkhtmltoimage',  # If in PATH
        'wkhtmltoimage.exe',  # Windows
        r'C:\Program Files\wkhtmltopdf\bin\wkhtmltoimage.exe',
        r'C:\Program Files (x86)\wkhtmltopdf\bin\wkhtmltoimage.exe',
        '/usr/local/bin/wkhtmltoimage',  # Linux/Mac
        '/usr/bin/wkhtmltoimage',
        '/opt/homebrew/bin/wkhtmltoimage',  # Mac with Homebrew
    ]
    
    for path in possible_paths:
        try:
            result = subprocess.run([path, '--version'], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                print(f"✅ Found wkhtmltoimage at: {path}")
                return path
        except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
            continue
    
    print("❌ wkhtmltoimage not found")
    return None
    
def clean_html_for_pdf(html_content):
    """Clean HTML content for PDF generation"""
    try:
        # Remove script tags that might cause issues
        html_content = re.sub(r'<script[^>]*>.*?</script>', '', html_content, flags=re.DOTALL)
        
        # Remove any external links that might cause rendering issues
        html_content = re.sub(r'href="http[^"]*"', 'href="#"', html_content)
        
        # Ensure proper HTML structure
        if '<!DOCTYPE html>' not in html_content:
            html_content = f'<!DOCTYPE html>\n<html>\n<head>\n<meta charset="UTF-8">\n</head>\n<body>\n{html_content}\n</body>\n</html>'
        
        return html_content
    except Exception as e:
        print(f"HTML cleaning error: {str(e)}")
        return html_content

def enhance_html_for_pdf(html_content):
    """Enhance HTML content for PDF generation"""
    return enhance_html_content(html_content, is_for_image=False)

def enhance_html_for_image(html_content):
    """Enhance HTML content specifically for image rendering"""
    return enhance_html_content(html_content, is_for_image=True)

def enhance_html_content(html_content, is_for_image=False):
    """Enhance HTML content for better rendering (PDF or Image)"""
    try:
        # Remove any existing DOCTYPE and html/head/body tags to avoid conflicts
        html_content = re.sub(r'<!DOCTYPE[^>]*>', '', html_content)
        html_content = re.sub(r'<html[^>]*>', '', html_content)
        html_content = re.sub(r'</html>', '', html_content)
        html_content = re.sub(r'<head[^>]*>.*?</head>', '', html_content, flags=re.DOTALL)
        html_content = re.sub(r'<body[^>]*>', '', html_content)
        html_content = re.sub(r'</body>', '', html_content)
        
        # Clean up whitespace
        html_content = html_content.strip()
        
        # Create enhanced HTML structure
        enhanced_html = f"""<!DOCTYPE html>
<html lang="en">
        <head>
            <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Email Content</title>
            <style>
        /* Reset and base styles */
        * {{
                    margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
                body {{
            font-family: Arial, Helvetica, sans-serif;
                    line-height: 1.6;
                    color: #333;
                    background-color: #ffffff;
            padding: 20px;
            font-size: 14px;
        }}
        
        /* Table styles */
                table {{
                    border-collapse: collapse;
                    width: 100%;
            margin: 10px 0;
                }}
        
                th, td {{
                    border: 1px solid #ddd;
            padding: 8px 12px;
                    text-align: left;
                }}
        
                th {{
                    background-color: #f8f9fa;
            font-weight: bold;
        }}
        
        /* Header styles */
        h1, h2, h3, h4, h5, h6 {{
            margin: 15px 0 10px 0;
                    color: #2c3e50;
                }}
        
        /* Paragraph styles */
        p {{
            margin: 10px 0;
        }}
        
        /* Link styles */
        a {{
            color: #007bff;
            text-decoration: none;
        }}
        
        a:hover {{
            text-decoration: underline;
        }}
        
        /* Image styles */
        img {{
            max-width: 100%;
            height: auto;
            display: block;
            margin: 10px 0;
        }}
        
        /* Watermark styles */
        .watermark {{
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            width: 100%;
            height: 100%;
            color: rgba(255, 0, 0, 0.3);
            font-size: 50px;
            font-weight: bold;
            text-align: center;
            transform: rotate(-45deg);
            transform-origin: center;
            pointer-events: none;
            z-index: 0;
        }}
        
        .content {{
            position: relative;
            z-index: 1;
                    padding: 20px;
        }}
        
        /* Responsive design */
        @media print {{
            body {{
                padding: 0;
            }}
        }}
        
        /* Additional styles for better rendering */
        .header, .footer {{
            font-size: 12px;
            color: #999;
            margin-bottom: 20px;
                    text-align: center;
                }}
        
        .unsubscribe {{
            font-size: 12px;
            color: #999;
                    text-align: center;
        }}
        
        /* Ensure proper spacing */
        br {{
            display: block;
            margin: 5px 0;
        }}
        
        /* Fix for inline styles */
        [style*="font-size"] {{
            font-size: inherit !important;
        }}
        
        /* Ensure tables are properly sized */
        table[border="1"] {{
            border: 1px solid #ddd !important;
        }}
        
        /* Fix for Impact font */
        .impact-font {{
            font-family: Impact, Arial, sans-serif !important;
                }}
            </style>
        </head>
        <body>
                    {html_content}
        </body>
</html>"""
    
        return enhanced_html
        
    except Exception as e:
        print(f"HTML enhancement error: {str(e)}")
    return html_content

def convert_html_to_pdf(html_content, subject, recipient_email):
    """
    Convert HTML content to PDF using wkhtmltopdf with fallback to ReportLab
    """
    try:
        # Create temporary PDF file
        temp_dir = tempfile.gettempdir()
        safe_recipient = re.sub(r'[^\w\-_.]', '_', recipient_email)
        safe_subject = re.sub(r'[^\w\-_.]', '_', subject[:30])
        pdf_filename = f"email_{safe_recipient}_{safe_subject}.pdf"
        pdf_path = os.path.join(temp_dir, pdf_filename)
        
        # Try wkhtmltopdf first for better HTML rendering
        if PDFKIT_AVAILABLE:
            wkhtmltopdf_path = find_wkhtmltopdf()
            if wkhtmltopdf_path:
                try:
                    # Enhance HTML content for better rendering
                    enhanced_html = enhance_html_for_pdf(html_content)
                    
                    # Configure pdfkit options
                    options = {
                        'page-size': 'A4',
                        'margin-top': '0.75in',
                        'margin-right': '0.75in',
                        'margin-bottom': '0.75in',
                        'margin-left': '0.75in',
                        'encoding': "UTF-8",
                        'no-outline': None,
                        'enable-local-file-access': None,
                        'disable-smart-shrinking': None,
                        'load-error-handling': 'ignore',
                        'load-media-error-handling': 'ignore',
                        'javascript-delay': 1000,
                        'no-stop-slow-scripts': None,
                        'custom-header': [
                            ('Accept-Encoding', 'gzip')
                        ],
                        'zoom': 1.0,
                        'dpi': 300,
                    }
                    
                    # Configure pdfkit with wkhtmltopdf path
                    config = pdfkit.configuration(wkhtmltopdf=wkhtmltopdf_path)
                    
                    # Convert HTML to PDF
                    pdfkit.from_string(enhanced_html, pdf_path, options=options, configuration=config)
                    
                    # Verify PDF was created successfully
                    if os.path.exists(pdf_path) and os.path.getsize(pdf_path) > 1000:
                        print(f"✅ PDF created successfully using wkhtmltopdf: {pdf_path}")
                        return pdf_path
                    else:
                        print(f"⚠️ wkhtmltopdf created PDF but it seems too small, falling back to ReportLab")
                        
                except Exception as e:
                    print(f"⚠️ wkhtmltopdf failed: {str(e)}, falling back to ReportLab")
            else:
                print("⚠️ wkhtmltopdf not found, using ReportLab fallback")
        
        # Fallback to ReportLab for basic PDF creation
        if PLAYWRIGHT_AVAILABLE: # Changed from REPORTLAB_AVAILABLE to PLAYWRIGHT_AVAILABLE
            return create_basic_pdf_with_reportlab(html_content, subject, recipient_email, pdf_path)
        else:
            print("❌ No PDF generation method available")
            return None
            
    except Exception as e:
        print(f"❌ PDF conversion error: {str(e)}")
        return None

def create_basic_pdf_with_reportlab(html_content, subject, recipient_email, pdf_path):
    """Create basic PDF using ReportLab as fallback"""
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.units import inch
        
        # Clean HTML content for text extraction
        clean_text = clean_html_for_pdf(html_content)
        
        # Create PDF
        c = canvas.Canvas(pdf_path, pagesize=letter)
        width, height = letter
        
        # Set font and size
        c.setFont("Helvetica", 12)
        
        # Add header
        c.drawString(1*inch, height-1*inch, f"Subject: {subject}")
        c.drawString(1*inch, height-1.2*inch, f"To: {recipient_email}")
        c.drawString(1*inch, height-1.4*inch, f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Add content
        y_position = height - 2*inch
        lines = clean_text.split('\n')
        
        for line in lines:
            if y_position < 1*inch:  # Start new page if needed
                c.showPage()
                c.setFont("Helvetica", 12)
                y_position = height - 1*inch
            
            # Simple text wrapping
            words = line.split()
            current_line = ""
            for word in words:
                test_line = current_line + " " + word if current_line else word
                if len(test_line) < 80:  # Rough character limit
                    current_line = test_line
                else:
                    if current_line:
                        c.drawString(1*inch, y_position, current_line)
                        y_position -= 0.2*inch
                    current_line = word
            
            if current_line:
                c.drawString(1*inch, y_position, current_line)
                y_position -= 0.2*inch
        
        c.save()
        
        if os.path.exists(pdf_path) and os.path.getsize(pdf_path) > 0:
            print(f"✅ Basic PDF created with ReportLab: {pdf_path}")
            return pdf_path
        else:
            return None
            
    except Exception as e:
        print(f"❌ ReportLab PDF creation error: {str(e)}")
        return None

def convert_html_to_image(html_content, subject, recipient_email):
    """
    Convert HTML content to image using modern Playwright-based rendering
    """
    try:
        # Create temporary image file
        temp_dir = tempfile.gettempdir()
        safe_recipient = re.sub(r'[^\w\-_.]', '_', recipient_email)
        safe_subject = re.sub(r'[^\w\-_.]', '_', subject[:30])
        img_filename = f"email_{safe_recipient}_{safe_subject}.png"
        img_path = os.path.join(temp_dir, img_filename)
        
        # Try Playwright first for perfect HTML rendering
        if PLAYWRIGHT_AVAILABLE:
            return convert_html_to_image_with_playwright(html_content, subject, recipient_email, img_path)
        
        # Fallback to wkhtmltoimage if available
        wkhtmltoimage_path = find_wkhtmltoimage()
        if wkhtmltoimage_path:
            return convert_html_to_image_with_wkhtmltoimage(html_content, subject, recipient_email, img_path)
        
        # Final fallback to basic PIL image
        if PIL_AVAILABLE:
            return create_simple_styled_image(html_content, subject, recipient_email, img_path)
        
        print("❌ No image generation method available")
        return None
        
    except Exception as e:
        print(f"❌ Image conversion error: {str(e)}")
        return None

def convert_html_to_image_with_playwright(html_content, subject, recipient_email, img_path):
    """Convert HTML to image using Playwright for perfect rendering"""
    try:
        # Enhance HTML content for better rendering
        enhanced_html = enhance_html_for_image(html_content)
        
        with sync_playwright() as p:
            # Launch browser
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            
            # Set viewport for consistent rendering
            page.set_viewport_size({"width": 800, "height": 1200})
            
            # Set content and wait for it to load
            page.set_content(enhanced_html, wait_until="networkidle")
            
            # Wait a bit for any dynamic content to render
            page.wait_for_timeout(2000)
            
            # Take screenshot
            page.screenshot(path=img_path, full_page=True)
            
            browser.close()
        
        if os.path.exists(img_path) and os.path.getsize(img_path) > 1000:
            print(f"✅ Perfect HTML image created with Playwright: {img_path}")
            return img_path
        else:
            print(f"⚠️ Playwright image seems too small, trying fallback")
            return None
        
    except Exception as e:
        print(f"⚠️ Playwright failed: {str(e)}, trying fallback")
        return None

def convert_html_to_image_with_wkhtmltoimage(html_content, subject, recipient_email, img_path):
    """Convert HTML to image using wkhtmltoimage"""
    try:
        # Enhance HTML content
        enhanced_html = enhance_html_for_image(html_content)
        
        # Create temporary HTML file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False, encoding='utf-8') as f:
            f.write(enhanced_html)
            html_file = f.name
        
        try:
            # Run wkhtmltoimage command
            wkhtmltoimage_path = find_wkhtmltoimage()
            cmd = [
                wkhtmltoimage_path,
                '--format', 'png',
                '--width', '800',
                '--height', '1200',
                '--quality', '100',
                '--encoding', 'UTF-8',
                '--enable-local-file-access',
                '--disable-smart-shrinking',
                '--load-error-handling', 'ignore',
                '--load-media-error-handling', 'ignore',
                '--javascript-delay', '1000',
                '--no-stop-slow-scripts',
                '--zoom', '1.0',
                '--dpi', '300',
                html_file,
                img_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0 and os.path.exists(img_path) and os.path.getsize(img_path) > 1000:
                print(f"✅ HTML image created with wkhtmltoimage: {img_path}")
                return img_path
            else:
                print(f"⚠️ wkhtmltoimage failed: {result.stderr}")
                return None
                
        finally:
            # Clean up temporary HTML file
            if os.path.exists(html_file):
                os.unlink(html_file)
        
    except Exception as e:
        print(f"⚠️ wkhtmltoimage failed: {str(e)}")
        return None

def create_simple_styled_image(html_content, subject, recipient_email, img_path):
    """Create a simple, styled image that looks professional"""
    try:
        from PIL import Image, ImageDraw, ImageFont
        
        # Create image with good dimensions
        width, height = 800, 1000
        img = Image.new('RGB', (width, height), color='white')
        draw = ImageDraw.Draw(img)
        
        # Try to load fonts
        try:
            font_large = ImageFont.truetype("arial.ttf", 20)
            font_normal = ImageFont.truetype("arial.ttf", 14)
            font_small = ImageFont.truetype("arial.ttf", 12)
        except:
            font_large = ImageFont.load_default()
            font_normal = ImageFont.load_default()
            font_small = ImageFont.load_default()
        
        y = 20
        
        # Draw header
        draw.rectangle([(0, y), (width, y + 60)], fill='#f8f9fa', outline='#dee2e6', width=1)
        draw.text((20, y + 10), f"Email: {subject}", fill='#2c3e50', font=font_large)
        draw.text((20, y + 35), f"To: {recipient_email}", fill='#6c757d', font=font_normal)
        y += 70
        
        # Parse and draw content
        content_lines = parse_html_simple(html_content)
        
        for line_data in content_lines:
            if y > height - 50:  # Don't go beyond image height
                break
                
            text = line_data.get('text', '')
            line_type = line_data.get('type', 'text')
            color = line_data.get('color', '#333333')
            font = font_normal
            
            if line_type == 'header':
                font = font_large
                # Draw header background
                draw.rectangle([(0, y), (width, y + 40)], fill='#e9ecef', outline='#dee2e6', width=1)
                draw.text((20, y + 10), text, fill=color, font=font)
                y += 45
            elif line_type == 'table_header':
                font = font_normal
                # Draw table header
                draw.rectangle([(0, y), (width, y + 35)], fill='#1e3a8a', outline='#dee2e6', width=1)
                draw.text((20, y + 8), text, fill='white', font=font)
                y += 40
            elif line_type == 'table_row':
                font = font_normal
                # Draw table row
                draw.rectangle([(0, y), (width, y + 30)], fill='#ffffff', outline='#dee2e6', width=1)
                draw.text((20, y + 5), text, fill=color, font=font)
                y += 35
            elif line_type == 'highlight':
                font = font_normal
                # Draw highlighted text
                draw.rectangle([(0, y), (width, y + 30)], fill='#fff3cd', outline='#ffeaa7', width=1)
                draw.text((20, y + 5), text, fill=color, font=font)
                y += 35
            else:
                # Regular text
                if text.strip():
                    # Wrap text if too long
                    words = text.split()
                    current_line = ""
                    for word in words:
                        test_line = current_line + " " + word if current_line else word
                        bbox = draw.textbbox((0, 0), test_line, font=font)
                        if bbox[2] - bbox[0] < width - 40:  # Leave margin
                            current_line = test_line
                        else:
                            if current_line:
                                draw.text((20, y), current_line, fill=color, font=font)
                                y += 20
                            current_line = word
                    if current_line:
                        draw.text((20, y), current_line, fill=color, font=font)
                        y += 20
                else:
                    y += 10
        
        # Save image
        img.save(img_path, format='PNG', quality=95)
        
        if os.path.exists(img_path) and os.path.getsize(img_path) > 0:
            print(f"✅ Simple styled image created successfully: {img_path}")
            return img_path
        else:
            return None
            
    except Exception as e:
        print(f"❌ Simple image creation error: {str(e)}")
        return None

def parse_html_simple(html_content):
    """Parse HTML content into simple text elements for basic image creation"""
    try:
        # Remove script tags
        html_content = re.sub(r'<script[^>]*>.*?</script>', '', html_content, flags=re.DOTALL)
        
        # Remove style tags
        html_content = re.sub(r'<style[^>]*>.*?</style>', '', html_content, flags=re.DOTALL)
        
        # Extract table data
        table_matches = re.findall(r'<table[^>]*>(.*?)</table>', html_content, re.DOTALL)
        lines = []
        
        for table_match in table_matches:
            # Extract table headers
            headers = re.findall(r'<th[^>]*>(.*?)</th>', table_match, re.DOTALL)
            for header in headers:
                clean_header = re.sub(r'<[^>]+>', '', header).strip()
                if clean_header:
                    lines.append({'type': 'table_header', 'text': clean_header, 'color': '#ffffff'})
            
            # Extract table rows
            rows = re.findall(r'<tr[^>]*>(.*?)</tr>', table_match, re.DOTALL)
            for row in rows:
                cells = re.findall(r'<td[^>]*>(.*?)</td>', row, re.DOTALL)
                for cell in cells:
                    clean_cell = re.sub(r'<[^>]+>', '', cell).strip()
                    if clean_cell:
                        lines.append({'type': 'table_row', 'text': clean_cell, 'color': '#333333'})
        
        # Extract headers
        headers = re.findall(r'<h[1-6][^>]*>(.*?)</h[1-6]>', html_content, re.DOTALL)
        for header in headers:
            clean_header = re.sub(r'<[^>]+>', '', header).strip()
            if clean_header:
                lines.append({'type': 'header', 'text': clean_header, 'color': '#2c3e50'})
        
        # Extract paragraphs
        paragraphs = re.findall(r'<p[^>]*>(.*?)</p>', html_content, re.DOTALL)
        for p in paragraphs:
            clean_p = re.sub(r'<[^>]+>', '', p).strip()
            if clean_p:
                lines.append({'type': 'text', 'text': clean_p, 'color': '#333333'})
        
        # Extract any remaining text
        remaining_text = re.sub(r'<[^>]+>', '', html_content).strip()
        if remaining_text:
            lines.append({'type': 'text', 'text': remaining_text, 'color': '#333333'})
        
        return lines
        
    except Exception as e:
        print(f"HTML parsing error: {str(e)}")
        # Fallback: return simple text
        text = clean_html_for_pdf(html_content)
        return [{'type': 'text', 'text': text, 'color': '#333333'}]

def convert_html_to_image_exact_preview(html_content, subject, recipient_email):
    """
    Convert HTML content to image that matches the preview exactly
    """
    try:
        # Try Playwright first for exact rendering
        if PLAYWRIGHT_AVAILABLE:
            temp_dir = tempfile.gettempdir()
            safe_recipient = re.sub(r'[^\w\-_.]', '_', recipient_email)
            safe_subject = re.sub(r'[^\w\-_.]', '_', subject[:30])
            img_filename = f"email_{safe_recipient}_{safe_subject}_exact.png"
            img_path = os.path.join(temp_dir, img_filename)
            
            return convert_html_to_image_with_playwright(html_content, subject, recipient_email, img_path)
        
        # Fallback to enhanced basic image creation
        return create_enhanced_basic_image(html_content, subject, recipient_email)
        
    except Exception as e:
        print(f"❌ Exact preview image creation error: {str(e)}")
        return None

def create_enhanced_basic_image(html_content, subject, recipient_email):
    """Create enhanced basic image when advanced methods fail"""
    try:
        temp_dir = tempfile.gettempdir()
        safe_recipient = re.sub(r'[^\w\-_.]', '_', recipient_email)
        safe_subject = re.sub(r'[^\w\-_.]', '_', subject[:30])
        img_filename = f"email_{safe_recipient}_{safe_subject}_enhanced.png"
        img_path = os.path.join(temp_dir, img_filename)
        
        return create_simple_styled_image(html_content, subject, recipient_email, img_path)
        
    except Exception as e:
        print(f"❌ Enhanced basic image creation error: {str(e)}")
        return None

# Check for required dependencies on import
if __name__ == "__main__":
    print("🔍 Checking dependencies...")
    
    if PDFKIT_AVAILABLE:
        print("✅ pdfkit available for PDF generation")
    else:
        print("❌ pdfkit not available - PDF generation will be limited")
    
    if PLAYWRIGHT_AVAILABLE:
        print("✅ playwright available for perfect HTML rendering")
    else:
        print("❌ playwright not available - install with: pip install playwright && playwright install chromium")
    
    if PIL_AVAILABLE:
        print("✅ PIL/Pillow available for basic image creation")
    else:
        print("❌ PIL/Pillow not available - install with: pip install Pillow")
    
    # Check for wkhtmltopdf
    wkhtmltopdf_path = find_wkhtmltopdf()
    if wkhtmltopdf_path:
        print(f"✅ wkhtmltopdf found at: {wkhtmltopdf_path}")
    else:
        print("❌ wkhtmltopdf not found - install from: https://wkhtmltopdf.org/downloads.html")
    
    # Check for wkhtmltoimage
    wkhtmltoimage_path = find_wkhtmltoimage()
    if wkhtmltoimage_path:
        print(f"✅ wkhtmltoimage found at: {wkhtmltoimage_path}")
    else:
        print("❌ wkhtmltoimage not found - comes with wkhtmltopdf installation")
