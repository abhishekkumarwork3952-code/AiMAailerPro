import re
import pandas as pd
import os
import json
import datetime
import random

class Utils:
    """Utility functions for the application"""
    
    @staticmethod
    def validate_email(email):
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def clean_email_list(emails):
        """Clean and validate email list"""
        cleaned_emails = []
        for email in emails:
            email = email.strip()
            if email and Utils.validate_email(email):
                cleaned_emails.append(email)
        return cleaned_emails
    
    @staticmethod
    def load_emails_from_file(file_path):
        """Load emails from various file formats"""
        try:
            if file_path.endswith('.csv'):
                df = pd.read_csv(file_path)
                # Try common column names
                email_columns = ['email', 'Email', 'EMAIL', 'email_address', 'Email Address']
                email_col = None
                for col in email_columns:
                    if col in df.columns:
                        email_col = col
                        break
                
                if email_col:
                    emails = df[email_col].dropna().tolist()
                else:
                    # Assume first column contains emails
                    emails = df.iloc[:, 0].dropna().tolist()
                
            elif file_path.endswith('.xlsx') or file_path.endswith('.xls'):
                df = pd.read_excel(file_path)
                # Try common column names
                email_columns = ['email', 'Email', 'EMAIL', 'email_address', 'Email Address']
                email_col = None
                for col in email_columns:
                    if col in df.columns:
                        email_col = col
                        break
                
                if email_col:
                    emails = df[email_col].dropna().tolist()
                else:
                    # Assume first column contains emails
                    emails = df.iloc[:, 0].dropna().tolist()
            
            elif file_path.endswith('.txt'):
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    emails = [line.strip() for line in content.split('\n') if line.strip()]
            
            else:
                return [], f"Unsupported file format: {os.path.splitext(file_path)[1]}"
            
            # Clean and validate emails
            cleaned_emails = Utils.clean_email_list(emails)
            return cleaned_emails, f"Loaded {len(cleaned_emails)} valid emails from {len(emails)} total entries"
            
        except Exception as e:
            return [], f"Error loading file: {str(e)}"
    
    @staticmethod
    def save_emails_to_file(emails, file_path):
        """Save emails to file"""
        try:
            if file_path.endswith('.csv'):
                df = pd.DataFrame({'email': emails})
                df.to_csv(file_path, index=False)
            elif file_path.endswith('.txt'):
                with open(file_path, 'w', encoding='utf-8') as f:
                    for email in emails:
                        f.write(f"{email}\n")
            else:
                return False, f"Unsupported file format: {os.path.splitext(file_path)[1]}"
            
            return True, f"Saved {len(emails)} emails to {file_path}"
            
        except Exception as e:
            return False, f"Error saving file: {str(e)}"
    
    @staticmethod
    def process_tags(text, email_data=None):
        """Process tags in text"""
        if not email_data:
            email_data = {}
        
        # Email tags
        text = text.replace('{email}', email_data.get('email', '{email}'))
        
        # Date and time tags
        now = datetime.datetime.now()
        text = text.replace('{date}', now.strftime('%Y-%m-%d'))
        text = text.replace('{time}', now.strftime('%H:%M:%S'))
        text = text.replace('{datetime}', now.strftime('%Y-%m-%d %H:%M:%S'))
        text = text.replace('{day}', now.strftime('%A'))
        text = text.replace('{month}', now.strftime('%B'))
        text = text.replace('{year}', str(now.year))
        
        # Random tags
        text = text.replace('{random_number}', str(random.randint(1, 1000)))
        text = text.replace('{random_letter}', random.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ'))
        text = text.replace('{random_id}', f"ID{random.randint(100000, 999999)}")
        
        # CSV column tags
        for key, value in email_data.items():
            text = text.replace(f'{{{key}}}', str(value))
        
        # Advanced tags
        text = text.replace('{first_name}', email_data.get('first_name', email_data.get('email', '').split('@')[0].split('.')[0].title()))
        text = text.replace('{last_name}', email_data.get('last_name', email_data.get('email', '').split('@')[0].split('.')[-1].title() if '.' in email_data.get('email', '').split('@')[0] else ''))
        text = text.replace('{domain}', email_data.get('email', '').split('@')[-1] if '@' in email_data.get('email', '') else '')
        
        return text
    
    @staticmethod
    def extract_emails_from_text(text):
        """Extract emails from text"""
        pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        emails = re.findall(pattern, text)
        return Utils.clean_email_list(emails)
    
    @staticmethod
    def generate_random_string(length=8):
        """Generate random string"""
        import string
        return ''.join(random.choices(string.ascii_letters + string.digits, k=length))
    
    @staticmethod
    def format_file_size(size_bytes):
        """Format file size in human readable format"""
        if size_bytes == 0:
            return "0B"
        
        size_names = ["B", "KB", "MB", "GB", "TB"]
        i = 0
        while size_bytes >= 1024 and i < len(size_names) - 1:
            size_bytes /= 1024.0
            i += 1
        
        return f"{size_bytes:.1f}{size_names[i]}"
    
    @staticmethod
    def get_file_info(file_path):
        """Get file information"""
        try:
            stat = os.stat(file_path)
            return {
                'size': Utils.format_file_size(stat.st_size),
                'modified': datetime.datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S'),
                'created': datetime.datetime.fromtimestamp(stat.st_ctime).strftime('%Y-%m-%d %H:%M:%S')
            }
        except Exception:
            return None
    
    @staticmethod
    def create_backup(file_path):
        """Create backup of file"""
        try:
            backup_path = f"{file_path}.backup_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"
            with open(file_path, 'r', encoding='utf-8') as src:
                with open(backup_path, 'w', encoding='utf-8') as dst:
                    dst.write(src.read())
            return True, backup_path
        except Exception as e:
            return False, str(e)
    
    @staticmethod
    def restore_backup(backup_path, original_path):
        """Restore file from backup"""
        try:
            with open(backup_path, 'r', encoding='utf-8') as src:
                with open(original_path, 'w', encoding='utf-8') as dst:
                    dst.write(src.read())
            return True, "Backup restored successfully"
        except Exception as e:
            return False, str(e)
    
    @staticmethod
    def validate_smtp_config(config):
        """Validate SMTP configuration"""
        required_fields = ['server', 'port', 'username', 'password']
        missing_fields = []
        
        for field in required_fields:
            if not config.get(field):
                missing_fields.append(field)
        
        if missing_fields:
            return False, f"Missing required fields: {', '.join(missing_fields)}"
        
        # Validate port
        try:
            port = int(config['port'])
            if port < 1 or port > 65535:
                return False, "Port must be between 1 and 65535"
        except ValueError:
            return False, "Port must be a number"
        
        # Validate server format
        if not re.match(r'^[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', config['server']):
            return False, "Invalid server format"
        
        return True, "SMTP configuration is valid"
    
    @staticmethod
    def sanitize_filename(filename):
        """Sanitize filename for safe saving"""
        # Remove or replace invalid characters
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '_')
        
        # Remove leading/trailing spaces and dots
        filename = filename.strip(' .')
        
        # Ensure filename is not empty
        if not filename:
            filename = "unnamed_file"
        
        return filename
    
    @staticmethod
    def get_available_tags():
        """Get list of available tags"""
        return {
            'Email Tags': {
                '{email}': 'Recipient email address',
                '{first_name}': 'First name from email',
                '{last_name}': 'Last name from email',
                '{domain}': 'Email domain'
            },
            'Date & Time Tags': {
                '{date}': 'Current date (YYYY-MM-DD)',
                '{time}': 'Current time (HH:MM:SS)',
                '{datetime}': 'Current date and time',
                '{day}': 'Current day name',
                '{month}': 'Current month name',
                '{year}': 'Current year'
            },
            'Random Tags': {
                '{random_number}': 'Random number (1-1000)',
                '{random_letter}': 'Random letter (A-Z)',
                '{random_id}': 'Random ID (ID100000-ID999999)'
            },
            'CSV Column Tags': {
                '{column_name}': 'Value from CSV column (replace column_name with actual column name)'
            },
            'Advanced Tags': {
                '{transaction_id}': 'Random transaction ID',
                '{receipt_number}': 'Random receipt number',
                '{customer_name}': 'Customer name placeholder'
            }
        }
    
    @staticmethod
    def log_message(message, log_file="app.log"):
        """Log message to file"""
        try:
            timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            log_entry = f"[{timestamp}] {message}\n"
            
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(log_entry)
        except Exception:
            pass  # Silently fail if logging fails
    
    @staticmethod
    def clear_logs(log_file="app.log"):
        """Clear log file"""
        try:
            with open(log_file, 'w', encoding='utf-8') as f:
                f.write("")
            return True, "Logs cleared successfully"
        except Exception as e:
            return False, f"Error clearing logs: {str(e)}"
