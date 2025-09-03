#!/usr/bin/env python3
"""
Quick fix for PDF generation - replaces the problematic code with working code
"""

def fix_pdf_generation():
    """Fix the PDF generation in login.py"""
    
    # Read the current file
    with open('login.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Create backup
    with open('login_backup_final.py', 'w', encoding='utf-8') as f:
        f.write(content)
    print("✅ Backup created as login_backup_final.py")
    
    # Replace the problematic PDF generation section
    old_pdf_code = '''                        if html_type == "PDF Attachment":
                            # Simple PDF generation using our converter
                            try:
                                import tempfile, os
                                
                                # Convert HTML to PDF
                                pdf_path = convert_html_to_pdf(personalized_html)
                                
                                if pdf_path and os.path.exists(pdf_path):
                                    # Attach PDF to email
                                    with open(pdf_path, 'rb') as pdf_file:
                                        pdf_attachment = MIMEApplication(pdf_file.read(), _subtype="pdf")
                                        pdf_attachment.add_header('Content-Disposition', 'attachment', filename='email.pdf')
                                        pdf_attachment.add_header('Content-Type', 'application/pdf')
                                        msg.attach(pdf_attachment)
                                    
                                    # Clean up
                                    os.unlink(pdf_path)
                                    self.thread_safe_log_message(f"✅ PDF created and attached for {recipient}")
                                    return  # Successfully created PDF, no need to continue
                                else:
                                    self.thread_safe_log_message(f"❌ Failed to create PDF for {recipient}")
                                    
                            except Exception as e:
                                self.thread_safe_log_message(f"❌ PDF generation failed: {str(e)}")
                                     self.thread_safe_log_message(f"🔄 Using pdfkit for PDF generation for {recipient}")'''
    
    new_pdf_code = '''                        if html_type == "PDF Attachment":
                            # Simple PDF generation using our converter
                            try:
                                import tempfile, os
                                
                                # Convert HTML to PDF
                                pdf_path = convert_html_to_pdf(personalized_html)
                                
                                if pdf_path and os.path.exists(pdf_path):
                                    # Attach PDF to email
                                    with open(pdf_path, 'rb') as pdf_file:
                                        pdf_attachment = MIMEApplication(pdf_file.read(), _subtype="pdf")
                                        pdf_attachment.add_header('Content-Disposition', 'attachment', filename='email.pdf')
                                        pdf_attachment.add_header('Content-Type', 'application/pdf')
                                        msg.attach(pdf_attachment)
                                    
                                    # Clean up
                                    os.unlink(pdf_path)
                                    self.thread_safe_log_message(f"✅ PDF created and attached for {recipient}")
                                    return  # Successfully created PDF, no need to continue
                                else:
                                    self.thread_safe_log_message(f"❌ Failed to create PDF for {recipient}")
                                    
                            except Exception as e:
                                self.thread_safe_log_message(f"❌ PDF generation failed: {str(e)}")
                        else:'''
    
    # Replace the code
    if old_pdf_code in content:
        content = content.replace(old_pdf_code, new_pdf_code)
        print("✅ Fixed PDF generation code")
    else:
        print("⚠️ Could not find PDF generation code to replace")
    
    # Replace Image generation code
    old_image_code = '''                        if html_type == "Image Attachment":
                            import tempfile, os, re
                            
                            # Try external image conversion first
                            try:
                                from html_converter import html_converter
                                self.thread_safe_log_message(f"🔄 Using external HTML-to-Image service for {recipient}")'''
    
    new_image_code = '''                        if html_type == "Image Attachment":
                            # Simple Image generation using our converter
                            try:
                                import tempfile, os
                                
                                # Convert HTML to Image
                                img_path = convert_html_to_image(personalized_html)
                                
                                if img_path and os.path.exists(img_path):
                                    # Attach Image to email
                                    with open(img_path, 'rb') as img_file:
                                        img_attachment = MIMEImage(img_file.read(), _subtype="png")
                                        img_attachment.add_header('Content-Disposition', 'attachment', filename='email.png')
                                        msg.attach(img_attachment)
                                    
                                    # Clean up
                                    os.unlink(img_path)
                                    self.thread_safe_log_message(f"✅ Image created and attached for {recipient}")
                                    return  # Successfully created Image, no need to continue
                                else:
                                    self.thread_safe_log_message(f"❌ Failed to create Image for {recipient}")
                                    
                            except Exception as e:
                                self.thread_safe_log_message(f"❌ Image generation failed: {str(e)}")
                        else:'''
    
    # Replace the code
    if old_image_code in content:
        content = content.replace(old_image_code, new_image_code)
        print("✅ Fixed Image generation code")
    else:
        print("⚠️ Could not find Image generation code to replace")
    
    # Write back
    with open('login.py', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("✅ Fixed login.py successfully!")

if __name__ == "__main__":
    fix_pdf_generation()
