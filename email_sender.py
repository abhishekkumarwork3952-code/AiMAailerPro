import smtplib
import os
import re
import pandas as pd
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
from email.mime.image import MIMEImage
import tempfile
import random
import datetime
import threading
import time
import json
from simple_pdf_converter import convert_html_to_pdf, convert_html_to_image

class EmailSender:
    """Handles email sending functionality"""
    
    def __init__(self):
        self.smtp_configs = []
        self.current_config_index = 0
        self.daily_limits = {}
        self.sent_counts = {}
        self.last_reset_dates = {}
    
    def load_smtp_configs(self, configs):
        """Load SMTP configurations"""
        self.smtp_configs = configs
        self._initialize_limits()
    
    def _initialize_limits(self):
        """Initialize daily limits and sent counts"""
        for i, config in enumerate(self.smtp_configs):
            if config.get('enabled', True):
                self.daily_limits[i] = config.get('daily_limit', 500)
                self.sent_counts[i] = config.get('sent_today', 0)
                self.last_reset_dates[i] = config.get('last_reset', datetime.date.today().isoformat())
    
    def _check_daily_limits(self):
        """Check and reset daily limits if needed"""
        today = datetime.date.today().isoformat()
        
        for i in self.sent_counts:
            if self.last_reset_dates.get(i) != today:
                self.sent_counts[i] = 0
                self.last_reset_dates[i] = today
    
    def _get_next_available_config(self):
        """Get next available SMTP configuration"""
        self._check_daily_limits()
        
        # Try current config first
        if (self.current_config_index < len(self.smtp_configs) and 
            self.smtp_configs[self.current_config_index].get('enabled', True) and
            self.sent_counts.get(self.current_config_index, 0) < self.daily_limits.get(self.current_config_index, 500)):
            return self.current_config_index
        
        # Try all configs
        for i, config in enumerate(self.smtp_configs):
            if (config.get('enabled', True) and 
                self.sent_counts.get(i, 0) < self.daily_limits.get(i, 500)):
                self.current_config_index = i
                return i
        
        return None
    
    def send_email(self, to_email, subject, html_content, attachment_type="pdf", 
                   personalized_from_name=None, progress_callback=None):
        """Send email with attachment"""
        try:
            config_index = self._get_next_available_config()
            if config_index is None:
                return False, "All SMTP configurations have reached daily limits"
            
            config = self.smtp_configs[config_index]
            
            # Create message
            msg = MIMEMultipart()
            msg['From'] = f"{personalized_from_name or config.get('from_name', 'AI Mailer Pro')} <{config['username']}>"
            msg['To'] = to_email
            msg['Subject'] = subject
            
            # Add HTML content
            msg.attach(MIMEText(html_content, 'html'))
            
            # Add attachment
            if attachment_type == "pdf":
                pdf_path = convert_html_to_pdf(html_content, subject, to_email)
                if pdf_path and os.path.exists(pdf_path):
                    with open(pdf_path, 'rb') as f:
                        pdf_attachment = MIMEApplication(f.read(), _subtype='pdf')
                        pdf_attachment.add_header('Content-Disposition', 'attachment', 
                                                filename=f"{subject.replace(' ', '_')}.pdf")
                        msg.attach(pdf_attachment)
            
            elif attachment_type == "image":
                img_path = convert_html_to_image(html_content, subject, to_email)
                if img_path and os.path.exists(img_path):
                    with open(img_path, 'rb') as f:
                        img_attachment = MIMEImage(f.read())
                        img_attachment.add_header('Content-Disposition', 'attachment', 
                                                filename=f"{subject.replace(' ', '_')}.png")
                        msg.attach(img_attachment)
            
            # Send email
            with smtplib.SMTP(config['server'], config['port']) as server:
                server.starttls()
                server.login(config['username'], config['password'])
                server.send_message(msg)
            
            # Update sent count
            self.sent_counts[config_index] = self.sent_counts.get(config_index, 0) + 1
            
            return True, f"Email sent successfully using SMTP {config_index + 1}"
            
        except Exception as e:
            return False, f"Failed to send email: {str(e)}"
    
    def send_bulk_emails(self, email_list, subject, html_content, attachment_type="pdf",
                        personalized_from_name=None, progress_callback=None):
        """Send bulk emails"""
        results = []
        total_emails = len(email_list)
        
        for i, email_data in enumerate(email_list):
            to_email = email_data.get('email', email_data) if isinstance(email_data, dict) else email_data
            
            success, message = self.send_email(
                to_email, subject, html_content, attachment_type, 
                personalized_from_name, progress_callback
            )
            
            results.append({
                'email': to_email,
                'success': success,
                'message': message
            })
            
            # Update progress
            if progress_callback:
                progress = ((i + 1) / total_emails) * 100
                progress_callback(progress, f"Sent {i + 1}/{total_emails}: {to_email}")
            
            # Small delay to avoid rate limiting
            time.sleep(0.5)
        
        return results
    
    def get_smtp_status(self):
        """Get status of all SMTP configurations"""
        self._check_daily_limits()
        
        status = []
        for i, config in enumerate(self.smtp_configs):
            if config.get('enabled', True):
                status.append({
                    'index': i + 1,
                    'server': config['server'],
                    'username': config['username'],
                    'daily_limit': self.daily_limits.get(i, 500),
                    'sent_today': self.sent_counts.get(i, 0),
                    'remaining': self.daily_limits.get(i, 500) - self.sent_counts.get(i, 0),
                    'enabled': True
                })
        
        return status
    
    def reset_daily_counts(self):
        """Reset daily sent counts"""
        today = datetime.date.today().isoformat()
        for i in self.sent_counts:
            self.sent_counts[i] = 0
            self.last_reset_dates[i] = today
    
    def test_smtp_connection(self, config_index):
        """Test SMTP connection"""
        if config_index >= len(self.smtp_configs):
            return False, "Invalid SMTP configuration index"
        
        config = self.smtp_configs[config_index]
        
        try:
            with smtplib.SMTP(config['server'], config['port']) as server:
                server.starttls()
                server.login(config['username'], config['password'])
                return True, "SMTP connection successful"
        except Exception as e:
            return False, f"SMTP connection failed: {str(e)}"
