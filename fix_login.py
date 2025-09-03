#!/usr/bin/env python3
"""
Simple fix to add PDF converter functionality to login.py
"""

def fix_login_pdf():
    """Add PDF converter functionality to login.py"""
    
    # Read the current file
    with open('login.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Create backup
    with open('login_backup_clean.py', 'w', encoding='utf-8') as f:
        f.write(content)
    print("✅ Backup created as login_backup_clean.py")
    
    # Add import for simple_pdf_converter
    if 'from simple_pdf_converter import convert_html_to_pdf, convert_html_to_image' not in content:
        # Find the import section and add our import
        import_pos = content.find('import requests  # For AWS API calls')
        if import_pos != -1:
            new_import = 'import requests  # For AWS API calls\nfrom simple_pdf_converter import convert_html_to_pdf, convert_html_to_image'
            content = content.replace('import requests  # For AWS API calls', new_import)
            print("✅ Added simple_pdf_converter import")
    
    # Find and replace the PDF generation section
    pdf_start = content.find('if html_type == "PDF Attachment":')
    if pdf_start != -1:
        # Find the end of the PDF section
        pdf_end = content.find('elif html_type == "Image Attachment":', pdf_start)
        if pdf_end == -1:
            pdf_end = content.find('else:', pdf_start)
        if pdf_end == -1:
            pdf_end = content.find('if html_type == "Image Attachment":', pdf_start)
        
        if pdf_end != -1:
            # Replace the entire PDF section
            old_pdf_section = content[pdf_start:pdf_end]
            new_pdf_section = '''                        if html_type == "PDF Attachment":
                            # Simple PDF generation using our converter
                            try:
                                import tempfile, os
                                
                                # Convert HTML to PDF
                                pdf_path = convert_html_to_pdf(personalized_html, personalized_subject, recipient)
                                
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
                                else:
                                    self.thread_safe_log_message(f"❌ Failed to create PDF for {recipient}")
                                    
                            except Exception as e:
                                self.thread_safe_log_message(f"❌ PDF generation failed: {str(e)}")
                        '''
            
            content = content.replace(old_pdf_section, new_pdf_section)
            print("✅ Fixed PDF generation code")
    
    # Find and replace the Image generation section
    img_start = content.find('if html_type == "Image Attachment":')
    if img_start != -1:
        # Find the end of the Image section
        img_end = content.find('else:', img_start)
        if img_end == -1:
            img_end = content.find('if html_type == "PDF Attachment":', img_start)
        
        if img_end != -1:
            # Replace the entire Image section
            old_img_section = content[img_start:img_end]
            new_img_section = '''                        if html_type == "Image Attachment":
                            # Simple Image generation using our converter
                            try:
                                import tempfile, os
                                
                                # Convert HTML to Image
                                img_path = convert_html_to_image(personalized_html, personalized_subject, recipient)
                                
                                if img_path and os.path.exists(img_path):
                                    # Attach Image to email
                                    with open(img_path, 'rb') as img_file:
                                        img_attachment = MIMEImage(img_file.read(), _subtype="png")
                                        img_attachment.add_header('Content-Disposition', 'attachment', filename='email.png')
                                        msg.attach(img_attachment)
                                    
                                    # Clean up
                                    os.unlink(img_path)
                                    self.thread_safe_log_message(f"✅ Image created and attached for {recipient}")
                                else:
                                    self.thread_safe_log_message(f"❌ Failed to create Image for {recipient}")
                                    
                            except Exception as e:
                                self.thread_safe_log_message(f"❌ Image generation failed: {str(e)}")
                        '''
            
            content = content.replace(old_img_section, new_img_section)
            print("✅ Fixed Image generation code")
    
    # Write back
    with open('login.py', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("✅ Fixed login.py successfully!")

if __name__ == "__main__":
    fix_login_pdf()
