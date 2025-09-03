#!/usr/bin/env python3
"""
Error-Free Email Application with PDF and Image Attachments
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import smtplib
import os
import re
import pandas as pd
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
from email.mime.image import MIMEImage
import threading
import time
import tempfile
from simple_pdf_converter import convert_html_to_pdf, convert_html_to_image

class ErrorFreeMailer:
    def __init__(self, root):
        self.root = root
        self.root.title("Error-Free Email Sender")
        self.root.geometry("800x600")
        
        # Variables
        self.smtp_server = tk.StringVar(value="smtp.gmail.com")
        self.smtp_port = tk.StringVar(value="587")
        self.email = tk.StringVar()
        self.password = tk.StringVar()
        self.subject = tk.StringVar()
        self.html_type = tk.StringVar(value="HTML Email")
        
        # Create GUI
        self.create_widgets()
        
    def create_widgets(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # SMTP Settings
        ttk.Label(main_frame, text="SMTP Settings", font=("Arial", 12, "bold")).grid(row=0, column=0, columnspan=2, pady=10)
        
        ttk.Label(main_frame, text="SMTP Server:").grid(row=1, column=0, sticky=tk.W, pady=2)
        ttk.Entry(main_frame, textvariable=self.smtp_server, width=30).grid(row=1, column=1, sticky=tk.W, pady=2)
        
        ttk.Label(main_frame, text="SMTP Port:").grid(row=2, column=0, sticky=tk.W, pady=2)
        ttk.Entry(main_frame, textvariable=self.smtp_port, width=30).grid(row=2, column=1, sticky=tk.W, pady=2)
        
        ttk.Label(main_frame, text="Email:").grid(row=3, column=0, sticky=tk.W, pady=2)
        ttk.Entry(main_frame, textvariable=self.email, width=30).grid(row=3, column=1, sticky=tk.W, pady=2)
        
        ttk.Label(main_frame, text="Password:").grid(row=4, column=0, sticky=tk.W, pady=2)
        ttk.Entry(main_frame, textvariable=self.password, show="*", width=30).grid(row=4, column=1, sticky=tk.W, pady=2)
        
        # Email Content
        ttk.Label(main_frame, text="Email Content", font=("Arial", 12, "bold")).grid(row=5, column=0, columnspan=2, pady=10)
        
        ttk.Label(main_frame, text="Subject:").grid(row=6, column=0, sticky=tk.W, pady=2)
        ttk.Entry(main_frame, textvariable=self.subject, width=50).grid(row=6, column=1, sticky=tk.W, pady=2)
        
        ttk.Label(main_frame, text="HTML Type:").grid(row=7, column=0, sticky=tk.W, pady=2)
        html_combo = ttk.Combobox(main_frame, textvariable=self.html_type, values=["HTML Email", "PDF Attachment", "Image Attachment"], state="readonly")
        html_combo.grid(row=7, column=1, sticky=tk.W, pady=2)
        
        ttk.Label(main_frame, text="HTML Content:").grid(row=8, column=0, sticky=tk.W, pady=2)
        self.html_text = scrolledtext.ScrolledText(main_frame, width=60, height=10)
        self.html_text.grid(row=8, column=1, sticky=(tk.W, tk.E), pady=2)
        
        # CSV File
        ttk.Label(main_frame, text="CSV File (optional):").grid(row=9, column=0, sticky=tk.W, pady=2)
        self.csv_path = tk.StringVar()
        ttk.Entry(main_frame, textvariable=self.csv_path, width=40).grid(row=9, column=1, sticky=tk.W, pady=2)
        ttk.Button(main_frame, text="Browse", command=self.browse_csv).grid(row=9, column=2, padx=5)
        
        # Send Button
        ttk.Button(main_frame, text="Send Email", command=self.send_email, style="Accent.TButton").grid(row=10, column=0, columnspan=2, pady=20)
        
        # Log
        ttk.Label(main_frame, text="Log:", font=("Arial", 10, "bold")).grid(row=11, column=0, sticky=tk.W, pady=5)
        self.log_text = scrolledtext.ScrolledText(main_frame, width=70, height=8)
        self.log_text.grid(row=12, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=2)
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
    def browse_csv(self):
        filename = filedialog.askopenfilename(
            title="Select CSV file",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if filename:
            self.csv_path.set(filename)
            
    def log_message(self, message):
        """Add message to log"""
        timestamp = time.strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
        self.root.update()
        
    def send_email(self):
        """Send email with PDF/Image attachment"""
        try:
            # Validate inputs
            if not self.email.get() or not self.password.get():
                messagebox.showerror("Error", "Please enter email and password")
                return
                
            if not self.subject.get():
                messagebox.showerror("Error", "Please enter subject")
                return
                
            html_content = self.html_text.get("1.0", tk.END).strip()
            if not html_content:
                messagebox.showerror("Error", "Please enter HTML content")
                return
            
            # Start sending in background thread
            thread = threading.Thread(target=self._send_email_thread, args=(html_content,))
            thread.daemon = True
            thread.start()
            
        except Exception as e:
            self.log_message(f"❌ Error: {str(e)}")
            
    def _send_email_thread(self, html_content):
        """Send email in background thread"""
        try:
            self.log_message("🔄 Starting email sending process...")
            
            # Get recipients from CSV or use default
            recipients = []
            if self.csv_path.get() and os.path.exists(self.csv_path.get()):
                try:
                    df = pd.read_csv(self.csv_path.get())
                    if 'email' in df.columns:
                        recipients = df['email'].dropna().tolist()
                    elif 'Email' in df.columns:
                        recipients = df['Email'].dropna().tolist()
                    else:
                        recipients = df.iloc[:, 0].dropna().tolist()  # First column
                    self.log_message(f"📧 Loaded {len(recipients)} recipients from CSV")
                except Exception as e:
                    self.log_message(f"⚠️ CSV loading failed: {str(e)}")
                    recipients = [self.email.get()]  # Use sender email as recipient
            else:
                recipients = [self.email.get()]  # Use sender email as recipient
                
            if not recipients:
                self.log_message("❌ No recipients found")
                return
                
            # Connect to SMTP
            self.log_message("🔗 Connecting to SMTP server...")
            server = smtplib.SMTP(self.smtp_server.get(), int(self.smtp_port.get()))
            server.starttls()
            server.login(self.email.get(), self.password.get())
            self.log_message("✅ SMTP connection established")
            
            # Send emails
            success_count = 0
            for i, recipient in enumerate(recipients):
                try:
                    self.log_message(f"📤 Sending to {recipient} ({i+1}/{len(recipients)})")
                    
                    # Create message
                    msg = MIMEMultipart()
                    msg['From'] = self.email.get()
                    msg['To'] = recipient
                    msg['Subject'] = self.subject.get()
                    
                    # Handle different HTML types
                    if self.html_type.get() == "PDF Attachment":
                        # Convert HTML to PDF
                        self.log_message(f"🔄 Converting HTML to PDF for {recipient}")
                        pdf_path = convert_html_to_pdf(html_content, self.subject.get(), recipient)
                        
                        if pdf_path and os.path.exists(pdf_path):
                            # Attach PDF
                            with open(pdf_path, 'rb') as pdf_file:
                                pdf_attachment = MIMEApplication(pdf_file.read(), _subtype="pdf")
                                pdf_attachment.add_header('Content-Disposition', 'attachment', filename='email.pdf')
                                msg.attach(pdf_attachment)
                            
                            # Add HTML content as body
                            msg.attach(MIMEText(html_content, 'html'))
                            
                            # Clean up
                            os.unlink(pdf_path)
                            self.log_message(f"✅ PDF attached for {recipient}")
                        else:
                            self.log_message(f"❌ PDF creation failed for {recipient}")
                            continue
                            
                    elif self.html_type.get() == "Image Attachment":
                        # Convert HTML to Image
                        self.log_message(f"🔄 Converting HTML to Image for {recipient}")
                        img_path = convert_html_to_image(html_content, self.subject.get(), recipient)
                        
                        if img_path and os.path.exists(img_path):
                            # Attach Image
                            with open(img_path, 'rb') as img_file:
                                img_attachment = MIMEImage(img_file.read(), _subtype="png")
                                img_attachment.add_header('Content-Disposition', 'attachment', filename='email.png')
                                msg.attach(img_attachment)
                            
                            # Add HTML content as body
                            msg.attach(MIMEText(html_content, 'html'))
                            
                            # Clean up
                            os.unlink(img_path)
                            self.log_message(f"✅ Image attached for {recipient}")
                        else:
                            self.log_message(f"❌ Image creation failed for {recipient}")
                            continue
                            
                    else:
                        # Regular HTML email
                        msg.attach(MIMEText(html_content, 'html'))
                    
                    # Send email
                    server.send_message(msg)
                    success_count += 1
                    self.log_message(f"✅ Email sent successfully to {recipient}")
                    
                    # Small delay between emails
                    time.sleep(1)
                    
                except Exception as e:
                    self.log_message(f"❌ Failed to send to {recipient}: {str(e)}")
            
            # Close connection
            server.quit()
            self.log_message(f"✅ Email sending completed! {success_count}/{len(recipients)} emails sent successfully")
            
        except Exception as e:
            self.log_message(f"❌ Email sending failed: {str(e)}")

def main():
    root = tk.Tk()
    app = ErrorFreeMailer(root)
    root.mainloop()

if __name__ == "__main__":
    main()
