import tkinter as tk
from tkinter import ttk, messagebox
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from email.mime.image import MIMEImage
import threading
import time
import os
import tempfile
import re
from simple_pdf_converter import convert_html_to_pdf, convert_html_to_image

class WorkingMailer:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("AI Mailer Pro - Working Version")
        self.root.geometry("900x700")
        
        # Variables
        self.smtp_config = {}
        self.recipients = []
        self.html_content = ""
        self.subject = ""
        self.html_type = "Inline (default)"
        
        # UI Setup
        self.setup_ui()
        
    def setup_ui(self):
        # Main frame with scrollbar
        main_canvas = tk.Canvas(self.root)
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=main_canvas.yview)
        scrollable_frame = ttk.Frame(main_canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: main_canvas.configure(scrollregion=main_canvas.bbox("all"))
        )
        
        main_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        main_canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack scrollbar and canvas
        scrollbar.pack(side="right", fill="y")
        main_canvas.pack(side="left", fill="both", expand=True)
        
        # SMTP Configuration
        ttk.Label(scrollable_frame, text="SMTP Configuration", font=('Arial', 14, 'bold')).grid(row=0, column=0, columnspan=2, pady=15)
        
        ttk.Label(scrollable_frame, text="SMTP Server:").grid(row=1, column=0, sticky=tk.W, pady=5, padx=10)
        self.smtp_server_var = tk.StringVar()
        ttk.Entry(scrollable_frame, textvariable=self.smtp_server_var, width=50).grid(row=1, column=1, sticky=tk.W, pady=5, padx=10)
        
        ttk.Label(scrollable_frame, text="Port:").grid(row=2, column=0, sticky=tk.W, pady=5, padx=10)
        self.smtp_port_var = tk.StringVar(value="587")
        ttk.Entry(scrollable_frame, textvariable=self.smtp_port_var, width=50).grid(row=2, column=1, sticky=tk.W, pady=5, padx=10)
        
        ttk.Label(scrollable_frame, text="Username:").grid(row=3, column=0, sticky=tk.W, pady=5, padx=10)
        self.smtp_username_var = tk.StringVar()
        ttk.Entry(scrollable_frame, textvariable=self.smtp_username_var, width=50).grid(row=3, column=1, sticky=tk.W, pady=5, padx=10)
        
        ttk.Label(scrollable_frame, text="Password:").grid(row=4, column=0, sticky=tk.W, pady=5, padx=10)
        self.smtp_password_var = tk.StringVar()
        ttk.Entry(scrollable_frame, textvariable=self.smtp_password_var, show="*", width=50).grid(row=4, column=1, sticky=tk.W, pady=5, padx=10)
        
        # Email Content
        ttk.Label(scrollable_frame, text="Email Content", font=('Arial', 14, 'bold')).grid(row=5, column=0, columnspan=2, pady=15)
        
        ttk.Label(scrollable_frame, text="Subject:").grid(row=6, column=0, sticky=tk.W, pady=5, padx=10)
        self.subject_var = tk.StringVar()
        ttk.Entry(scrollable_frame, textvariable=self.subject_var, width=50).grid(row=6, column=1, sticky=tk.W, pady=5, padx=10)
        
        ttk.Label(scrollable_frame, text="HTML Type:").grid(row=7, column=0, sticky=tk.W, pady=5, padx=10)
        self.html_type_var = tk.StringVar(value="Inline (default)")
        html_type_combo = ttk.Combobox(scrollable_frame, textvariable=self.html_type_var, 
                                      values=["Inline (default)", "PDF Attachment", "Image Attachment"], 
                                      state="readonly", width=47)
        html_type_combo.grid(row=7, column=1, sticky=tk.W, pady=5, padx=10)
        
        ttk.Label(scrollable_frame, text="HTML Content:").grid(row=8, column=0, sticky=tk.W, pady=5, padx=10)
        self.html_text = tk.Text(scrollable_frame, height=12, width=60)
        self.html_text.grid(row=8, column=1, sticky=tk.W, pady=5, padx=10)
        
        ttk.Label(scrollable_frame, text="Recipients (one per line):").grid(row=9, column=0, sticky=tk.W, pady=5, padx=10)
        self.recipients_text = tk.Text(scrollable_frame, height=6, width=60)
        self.recipients_text.grid(row=9, column=1, sticky=tk.W, pady=5, padx=10)
        
        # Buttons
        button_frame = ttk.Frame(scrollable_frame)
        button_frame.grid(row=10, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="Send Emails", command=self.send_emails, style='Accent.TButton').pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="Test Connection", command=self.test_connection).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="Load Sample", command=self.load_sample).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="Clear All", command=self.clear_all).pack(side=tk.LEFT, padx=10)
        
        # Status
        self.status_var = tk.StringVar(value="Ready to send emails")
        status_label = ttk.Label(scrollable_frame, textvariable=self.status_var, foreground="blue", font=('Arial', 10))
        status_label.grid(row=11, column=0, columnspan=2, pady=15)
        
        # Progress bar
        self.progress = ttk.Progressbar(scrollable_frame, mode='determinate')
        self.progress.grid(row=12, column=0, columnspan=2, pady=5, padx=10, sticky=(tk.W, tk.E))
        
    def load_sample(self):
        """Load sample email content"""
        sample_html = """
<style>
body{margin:0;padding:0;background:#f4f4f4;font-family:Calibri, Arial, sans-serif;}
.wrapper{max-width:640px;margin:20px auto;background:#fff;border-radius:8px;box-shadow:0 2px 8px rgba(0,0,0,0.1);}
.header{background:#ffd700;padding:15px;text-align:center;}
.alert{text-align:center;color:#d63031; font-size:18px;font-weight:bold;margin:15px 0;}
.invoice-header{background:#fdd835;padding:10px;font-weight:bold;}
.cta{text-align:center;margin:25px 0;}
.footer {background:#333;color:#fff;text-align:center;padding: 15px;font-size:13px;}
</style>
<div class="wrapper">
    <div class="header">
        <h1>Billing Notification</h1>
    </div>
    <div class="body">
        <p>Customer Support Hotline: 1 (800) 000-0000</p>
        <p>User: [EMAIL]</p>
        <p>We wanted to let you know that your subscription for SecuraPro Security Suite will renew on August 28, 2025 12:40 PM.</p>
        <div class="invoice-header">Renewal Details</div>
        <p>Product: SecuraPro Security Suite</p>
        <p>Duration: 1 Year</p>
        <p>Amount: $577.60.00</p>
        <p>If you wish to cancel or dispute this renewal, please contact support immediately at the number provided above.</p>
        <div class="cta">
            <a href="#">Reach Support: 1 (800) 000-0000</a>
        </div>
    </div>
    <div class="footer">
        <p>© 2025 SecuraPro Inc. All rights reserved.</p>
        <p>Unsubscribe</p>
    </div>
</div>
        """
        
        self.html_text.delete(1.0, tk.END)
        self.html_text.insert(1.0, sample_html)
        
        self.subject_var.set("Billing Notification")
        
        self.recipients_text.delete(1.0, tk.END)
        self.recipients_text.insert(1.0, "test@example.com\nuser@domain.com")
        
        self.status_var.set("Sample loaded successfully")
    
    def clear_all(self):
        """Clear all fields"""
        self.html_text.delete(1.0, tk.END)
        self.subject_var.set("")
        self.recipients_text.delete(1.0, tk.END)
        self.status_var.set("All fields cleared")
    
    def test_connection(self):
        """Test SMTP connection"""
        try:
            self.status_var.set("Testing connection...")
            self.root.update()
            
            server = smtplib.SMTP(self.smtp_server_var.get(), int(self.smtp_port_var.get()))
            server.starttls(context=ssl.create_default_context())
            server.login(self.smtp_username_var.get(), self.smtp_password_var.get())
            server.quit()
            
            self.status_var.set("Connection successful!")
            messagebox.showinfo("Success", "SMTP connection test successful!")
            
        except Exception as e:
            self.status_var.set("Connection failed")
            messagebox.showerror("Error", f"Connection failed: {str(e)}")
    
    def send_emails(self):
        """Send emails in a separate thread"""
        threading.Thread(target=self._send_emails_thread, daemon=True).start()
    
    def _send_emails_thread(self):
        """Send emails in background thread"""
        try:
            # Get email data
            self.smtp_config = {
                'server': self.smtp_server_var.get(),
                'port': int(self.smtp_port_var.get()),
                'username': self.smtp_username_var.get(),
                'password': self.smtp_password_var.get()
            }
            
            self.html_content = self.html_text.get(1.0, tk.END)
            self.subject = self.subject_var.get()
            self.html_type = self.html_type_var.get()
            
            recipients_text = self.recipients_text.get(1.0, tk.END).strip()
            self.recipients = [email.strip() for email in recipients_text.split('\n') if email.strip()]
            
            if not self.recipients:
                messagebox.showerror("Error", "Please enter at least one recipient email")
                return
            
            if not self.html_content.strip():
                messagebox.showerror("Error", "Please enter HTML content")
                return
            
            self.status_var.set(f"Sending {len(self.recipients)} emails...")
            self.progress['maximum'] = len(self.recipients)
            self.progress['value'] = 0
            
            # Send emails
            success_count = 0
            for i, recipient in enumerate(self.recipients, 1):
                try:
                    self.status_var.set(f"Sending email {i}/{len(self.recipients)} to {recipient}")
                    self.progress['value'] = i
                    self.root.update()
                    
                    if self.send_single_email(recipient):
                        success_count += 1
                    
                    time.sleep(1)  # Delay between emails
                    
                except Exception as e:
                    print(f"Error sending to {recipient}: {str(e)}")
            
            self.status_var.set(f"Sent {success_count}/{len(self.recipients)} emails successfully")
            self.progress['value'] = 0
            messagebox.showinfo("Complete", f"Sent {success_count}/{len(self.recipients)} emails successfully")
            
        except Exception as e:
            self.status_var.set("Error occurred")
            self.progress['value'] = 0
            messagebox.showerror("Error", f"Error: {str(e)}")
    
    def send_single_email(self, recipient):
        """Send a single email"""
        try:
            # Create message
            msg = MIMEMultipart('mixed')
            msg['From'] = self.smtp_config['username']
            msg['To'] = recipient
            msg['Subject'] = self.subject
            
            # Replace email placeholder
            personalized_html = self.html_content.replace('[EMAIL]', recipient)
            
            # Handle different HTML types
            if self.html_type == "PDF Attachment":
                return self.send_with_pdf_attachment(msg, personalized_html, recipient)
            elif self.html_type == "Image Attachment":
                return self.send_with_image_attachment(msg, personalized_html, recipient)
            else:
                return self.send_inline_html(msg, personalized_html, recipient)
                
        except Exception as e:
            print(f"Error in send_single_email: {str(e)}")
            return False
    
    def send_with_pdf_attachment(self, msg, html_content, recipient):
        """Send email with PDF attachment"""
        try:
            # Convert HTML to PDF
            pdf_path = convert_html_to_pdf(html_content)
            
            if pdf_path and os.path.exists(pdf_path):
                # Attach PDF
                with open(pdf_path, 'rb') as pdf_file:
                    pdf_attachment = MIMEApplication(pdf_file.read(), _subtype="pdf")
                    pdf_attachment.add_header('Content-Disposition', 'attachment', filename='email.pdf')
                    pdf_attachment.add_header('Content-Type', 'application/pdf')
                    msg.attach(pdf_attachment)
                
                # Clean up
                os.unlink(pdf_path)
                
                # Add plain text body
                clean_text = self.clean_html_content(html_content)
                text_part = MIMEText(clean_text, 'plain', 'utf-8')
                msg.attach(text_part)
                
                # Send email
                return self.send_email(msg)
            else:
                print(f"Failed to create PDF for {recipient}")
                return False
                
        except Exception as e:
            print(f"Error in send_with_pdf_attachment: {str(e)}")
            return False
    
    def send_with_image_attachment(self, msg, html_content, recipient):
        """Send email with image attachment"""
        try:
            # Convert HTML to Image
            img_path = convert_html_to_image(html_content)
            
            if img_path and os.path.exists(img_path):
                # Attach Image
                with open(img_path, 'rb') as img_file:
                    img_attachment = MIMEImage(img_file.read(), _subtype="png")
                    img_attachment.add_header('Content-Disposition', 'attachment', filename='email.png')
                    msg.attach(img_attachment)
                
                # Clean up
                os.unlink(img_path)
                
                # Add plain text body
                clean_text = self.clean_html_content(html_content)
                text_part = MIMEText(clean_text, 'plain', 'utf-8')
                msg.attach(text_part)
                
                # Send email
                return self.send_email(msg)
            else:
                print(f"Failed to create image for {recipient}")
                return False
                
        except Exception as e:
            print(f"Error in send_with_image_attachment: {str(e)}")
            return False
    
    def send_inline_html(self, msg, html_content, recipient):
        """Send email with inline HTML"""
        try:
            # Add HTML content
            html_part = MIMEText(html_content, 'html', 'utf-8')
            msg.attach(html_part)
            
            # Send email
            return self.send_email(msg)
            
        except Exception as e:
            print(f"Error in send_inline_html: {str(e)}")
            return False
    
    def clean_html_content(self, html_content):
        """Clean HTML content to extract plain text"""
        # Remove HTML tags
        clean_text = re.sub(r'<[^>]+>', '', html_content)
        # Remove CSS content
        clean_text = re.sub(r'\{[^}]*\}', '', clean_text)
        # Remove CSS selectors
        clean_text = re.sub(r'[.#][a-zA-Z0-9_-]+\s*', '', clean_text)
        # Clean up whitespace
        clean_text = re.sub(r'\s+', ' ', clean_text).strip()
        return clean_text
    
    def send_email(self, msg):
        """Send the email via SMTP"""
        try:
            server = smtplib.SMTP(self.smtp_config['server'], self.smtp_config['port'])
            server.starttls(context=ssl.create_default_context())
            server.login(self.smtp_config['username'], self.smtp_config['password'])
            
            text = msg.as_string()
            server.sendmail(self.smtp_config['username'], msg['To'], text)
            server.quit()
            
            return True
            
        except Exception as e:
            print(f"SMTP error: {str(e)}")
            return False
    
    def run(self):
        """Start the application"""
        self.root.mainloop()

if __name__ == "__main__":
    app = WorkingMailer()
    app.run()
