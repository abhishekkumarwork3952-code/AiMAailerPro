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
import webbrowser
import tempfile
import random
import datetime
import threading
import time
import sys
import json
import requests  # For AWS API calls
 
# Optional HTML preview renderers
try:
    from tkinterweb import HtmlFrame  # pip install tkinterweb
except Exception:
    HtmlFrame = None
try:
    from tkhtmlview import HTMLLabel  # pip install tkhtmlview
except Exception:
    HTMLLabel = None

# Optional dependencies - handle gracefully if not available
try:
    import pdfkit
    PDFKIT_AVAILABLE = True
except ImportError:
    PDFKIT_AVAILABLE = False
    print("pdfkit not available - PDF generation will be disabled")

try:
    import imgkit
    IMGKIT_AVAILABLE = True
except ImportError:
    IMGKIT_AVAILABLE = False
    print("imgkit not available - Image generation will be disabled")

try:
    from PIL import Image, ImageTk, ImageDraw, ImageFont
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("PIL/Pillow not available - Image features will be disabled")

# Optional ReportLab for PDF fallback
try:
    from reportlab.pdfgen import canvas  # noqa: F401
    REPORTLAB_AVAILABLE = True
except Exception:
    REPORTLAB_AVAILABLE = False

class AWSPanelConnection:
    """Connection to AWS hosted admin panel"""
    def __init__(self):
        self.base_url = "http://16.170.250.233"
        self.session = None
        self.is_connected = False
        self.user_data = None
    
    def login(self, username, password):
        """Login to AWS admin panel"""
        try:
            print(f"[AWS Panel] Attempting login for user: {username}")
            print(f"[AWS Panel] Connecting to: {self.base_url}")
            
            # Create session
            self.session = requests.Session()
            
            # Get login page to get CSRF token
            response = self.session.get(f"{self.base_url}/", timeout=10)
            if response.status_code != 200:
                return False, f"Could not access panel: {response.status_code}"
            
            # Extract CSRF token
            import re
            csrf_match = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', response.text)
            if not csrf_match:
                return False, "Could not get CSRF token"
            
            csrf_token = csrf_match.group(1)
            print(f"[AWS Panel] CSRF token obtained: {csrf_token[:20]}...")
            
            # Login data - Django panel expects 'username' field
            login_data = {
                'username': username,  # Django panel expects 'username', not 'user_id'
                'password': password,
                'csrfmiddlewaretoken': csrf_token
            }
            
            # Submit login
            print(f"[AWS Panel] Submitting login data...")
            response = self.session.post(f"{self.base_url}/login/", data=login_data, timeout=10)
            
            print(f"[AWS Panel] Login response status: {response.status_code}")
            print(f"[AWS Panel] Response URL: {response.url}")
            
            # Check if login was successful
            if response.status_code == 200:
                # Enhanced login success detection
                response_text = response.text.lower()
                
                # Look for success indicators
                success_indicators = ['dashboard', 'welcome', 'logout', 'profile', 'admin', 'user created']
                failure_indicators = ['login', 'username', 'password', 'invalid', 'incorrect']
                
                success_count = sum(1 for indicator in success_indicators if indicator in response_text)
                failure_count = sum(1 for indicator in failure_indicators if indicator in response_text)
                
                print(f"[AWS Panel] Success indicators found: {success_count}")
                print(f"[AWS Panel] Failure indicators found: {failure_count}")
                
                # Check if we're redirected away from login page
                if response.url != f"{self.base_url}/" and response.url != f"{self.base_url}/login/":
                    print(f"[AWS Panel] Redirected to: {response.url}")
                    self.is_connected = True
                    self.user_data = {'username': username, 'role': 'panel_user'}
                    print(f"[AWS Panel] Login successful! (redirect detected)")
                    return True, "Login successful!"
                
                # Check content-based success
                if success_count > failure_count:
                    self.is_connected = True
                    self.user_data = {'username': username, 'role': 'panel_user'}
                    print(f"[AWS Panel] Login successful! (content analysis)")
                    return True, "Login successful!"
                else:
                    print(f"[AWS Panel] Still on login page - login failed")
                    return False, "Invalid username or password"
            else:
                return False, f"Login failed with status: {response.status_code}"
                
        except Exception as e:
            return False, f"Login error: {str(e)}"
    
    def get_users(self):
        """Get list of users from panel"""
        if not self.is_connected:
            return False, "Not connected to panel"
        
        try:
            # Try to access users page
            response = self.session.get(f"{self.base_url}/users/", timeout=10)
            if response.status_code == 200:
                # Parse users from response
                import re
                users = re.findall(r'<tr[^>]*>.*?<td[^>]*>([^<]+)</td>.*?</tr>', response.text, re.DOTALL)
                return True, users
            else:
                return False, f"Could not access users: {response.status_code}"
        except Exception as e:
            return False, f"Error getting users: {str(e)}"
    
    def create_user(self, username, password, email=""):
        """Create a new user in panel"""
        if not self.is_connected:
            return False, "Not connected to panel"
        
        try:
            # Try to access user creation page
            response = self.session.get(f"{self.base_url}/users/create/", timeout=10)
            if response.status_code == 200:
                # Extract CSRF token for user creation
                import re
                csrf_match = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', response.text)
                if not csrf_match:
                    return False, "Could not get CSRF token for user creation"
                
                csrf_token = csrf_match.group(1)
                
                # Create user data
                user_data = {
                    'username': username,
                    'password': password,
                    'email': email,
                    'csrfmiddlewaretoken': csrf_token
                }
                
                # Submit user creation
                response = self.session.post(f"{self.base_url}/users/create/", data=user_data, timeout=10)
                if response.status_code == 200:
                    if 'success' in response.text.lower() or 'created' in response.text.lower():
                        return True, f"User {username} created successfully"
                    else:
                        return False, "User creation failed"
                else:
                    return False, f"User creation failed: {response.status_code}"
            else:
                return False, f"Could not access user creation: {response.status_code}"
        except Exception as e:
            return False, f"Error creating user: {str(e)}"
    
    def delete_user(self, username):
        """Delete a user from panel"""
        if not self.is_connected:
            return False, "Not connected to panel"
        
        try:
            # Try to access user deletion
            response = self.session.post(f"{self.base_url}/users/delete/", 
                                       data={'username': username}, timeout=10)
            if response.status_code == 200:
                if 'success' in response.text.lower() or 'deleted' in response.text.lower():
                    return True, f"User {username} deleted successfully"
                else:
                    return False, "User deletion failed"
            else:
                return False, f"User deletion failed: {response.status_code}"
        except Exception as e:
            return False, f"Error deleting user: {str(e)}"
    
    def test_connection(self):
        """Test if we can reach the panel"""
        try:
            response = requests.get(f"{self.base_url}/", timeout=5)
            return response.status_code == 200
        except:
            return False

class AIMailerPro:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("AI Mailer Pro")
        
        # Set window size to 70% of screen for better fit and less empty space
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        window_width = int(screen_width * 0.70)
        window_height = int(screen_height * 0.75)
        
        # Center the window but ensure it doesn't go below taskbar
        x = (screen_width - window_width) // 2
        y = max(0, (screen_height - window_height) // 2 - 20)  # Move up 20px to avoid taskbar
        
        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")
        self.root.resizable(True, True)  # Allow resizing
        self.root.minsize(1000, 700)  # Smaller minimum window size
        self.root.configure(bg='black')

        # Use default Tk icon (reverted per request)
        self.app_icon = None
        
        # Initialize attributes first
        self.console = None
        self.status_var = tk.StringVar()
        self.attachments = []
        # Sending state controls
        self.is_sending = False
        self.stop_event = threading.Event()
        self.pause_event = threading.Event()
        
        # Light theme color scheme (AI Mailer Pro style)
        self.bg_color = '#ffffff'  # White background
        self.text_color = '#000000'  # Black text
        self.accent_color = '#007bff'  # Light blue accent (header banner)
        self.highlight_color = '#0056b3'  # Dark blue highlight
        self.error_color = '#dc3545'  # Red for errors
        self.success_color = '#28a745'  # Green for success
        self.warning_color = '#ffc107'  # Orange for warnings
        
        # Multiple SMTP Configuration with rotation and limits
        self.smtp_configs = []
        # Initialize with 10 SMTP configurations
        for i in range(10):
            self.smtp_configs.append({
            'server': 'smtp.gmail.com',
            'port': 587,
            'username': '',
            'password': '',
                'from_name': f'  {i + 1}',
                'daily_limit': 500,
                'sent_today': 0,
                'last_reset': datetime.date.today().isoformat(),
                'enabled': True
            })
        self.current_smtp_index = 0
        self.smtp_rotation_enabled = True
        
        # AWS Admin Panel Connection
        self.aws_connection = AWSPanelConnection()
        self.aws_connected = False
        self.aws_user_data = None
        
        # Configure theme and create widgets
        self.configure_hacker_theme()
        self.create_widgets()

    def _load_app_login_credentials(self):
        """Load app login credentials from env or optional config fields.
        Falls back to defaults 'admin'/'admin' if not provided."""
        username = os.environ.get('APP_LOGIN_USER')
        password = os.environ.get('APP_LOGIN_PASS')
        try:
            if os.path.exists('mailer_config.json'):
                with open('mailer_config.json', 'r', encoding='utf-8') as f:
                    cfg = json.load(f)
                username = cfg.get('app_user', username)
                password = cfg.get('app_pass', password)
        except Exception:
            # Ignore config parsing issues; keep env/defaults
            pass
        if not username:
            username = 'admin'
        if not password:
            password = 'admin'
        return username, password

    def _pre_gui_login(self):
        """Show a simple login dialog before loading the main UI."""
        print('[Login] Starting app...')
        
        try:
            # Show simple login dialog
            self.show_simple_login_popup()
            print('[Login] Login successful - Starting application...')
        except Exception as e:
            print(f'[Login] Error during login: {e}')
            # Clear any existing windows
            try:
                self.root.destroy()
            except:
                pass
            os._exit(1)
        
            return

    def show_simple_login_popup(self):
        """Show a simple login dialog that connects to AWS Panel."""
        print("[Login] Creating simple login dialog...")
        
        # Create a simple login window
        login_win = tk.Toplevel(self.root)
        login_win.title("AI Mailer Pro - AWS Panel Login")
        login_win.resizable(False, False)
        login_win.configure(bg='#ffffff')
        login_win.transient(self.root)
        login_win.grab_set()
        
        # Center the window
        w, h = 400, 300
        sw = login_win.winfo_screenwidth()
        sh = login_win.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 2
        login_win.geometry(f"{w}x{h}+{x}+{y}")
        
        # Make it visible and on top
        login_win.deiconify()
        login_win.lift()
        login_win.focus_force()
        
        # Main frame
        main_frame = tk.Frame(login_win, bg='#ffffff')
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Title
        title_label = tk.Label(
            main_frame, 
            text="AI Mailer Pro", 
            font=('Segoe UI', 18, 'bold'),
            fg='#007bff',
            bg='#ffffff'
        )
        title_label.pack(pady=(0, 10))
        
        subtitle_label = tk.Label(
            main_frame,
            text="AWS Panel Connection",
            font=('Segoe UI', 10),
            fg='#666666',
            bg='#ffffff'
        )
        subtitle_label.pack(pady=(0, 20))
        
        # Username field
        tk.Label(main_frame, text="Username:", fg='#333333', bg='#ffffff', font=('Segoe UI', 10)).pack(anchor='w')
        username_var = tk.StringVar()
        username_entry = tk.Entry(main_frame, textvariable=username_var, font=('Segoe UI', 10), bg='#ffffff', fg='#333333', relief='solid', bd=1)
        username_entry.pack(fill='x', pady=(5, 15))
        username_entry.focus()
        
        # Password field
        tk.Label(main_frame, text="Password:", fg='#333333', bg='#ffffff', font=('Segoe UI', 10)).pack(anchor='w')
        password_var = tk.StringVar()
        password_entry = tk.Entry(main_frame, textvariable=password_var, show='*', font=('Segoe UI', 10), bg='#ffffff', fg='#333333', relief='solid', bd=1)
        password_entry.pack(fill='x', pady=(5, 20))
        
        # Status label
        status_label = tk.Label(main_frame, text="", fg='#007bff', bg='#ffffff', font=('Segoe UI', 9))
        status_label.pack(pady=(0, 15))
        
        # Buttons frame
        button_frame = tk.Frame(main_frame, bg='#ffffff')
        button_frame.pack(fill='x')
        
        # Login function
        def do_login():
            username = username_var.get().strip()
            password = password_var.get()
            
            if not username or not password:
                status_label.config(text="Please enter both username and password", fg='#dc3545')
                return
            
            status_label.config(text="Connecting to AWS Panel...", fg='#007bff')
            
            # Try to login
            success, message = self.aws_connection.login(username, password)
            
            if success:
                self.aws_connected = True
                self.aws_user_data = self.aws_connection.user_data
                status_label.config(text="✅ Login successful!", fg='#28a745')
                login_win.after(1000, login_win.destroy)
                print(f"[Login] User '{username}' authenticated successfully")
            else:
                status_label.config(text=f"❌ {message}", fg='#dc3545')
                print(f"[Login] Login failed: {message}")
        
        # Login button
        login_btn = tk.Button(
            button_frame, 
            text="Login", 
            command=do_login,
            bg='#007bff',
            fg='white',
            font=('Segoe UI', 10, 'bold'),
            relief='flat',
            padx=30,
            pady=8
        )
        login_btn.pack(side='left', padx=(0, 10))
        
        # Exit button
        exit_btn = tk.Button(
            button_frame,
            text="Exit",
            command=lambda: [login_win.destroy(), self.root.destroy()],
            bg='#6c757d',
            fg='white',
            font=('Segoe UI', 10),
            relief='flat',
            padx=30,
            pady=8
        )
        exit_btn.pack(side='right')
        
        # Bind Enter key to login
        def on_enter(event):
            do_login()
        
        username_entry.bind('<Return>', on_enter)
        password_entry.bind('<Return>', on_enter)
        
        # Handle window close
        login_win.protocol('WM_DELETE_WINDOW', lambda: [login_win.destroy(), self.root.destroy()])
        
        # Wait for user to finish
        self.root.wait_window(login_win)
        
        # Check if login was successful
        if not self.aws_connected:
            print("[Login] Login failed - exiting application")
            try:
                self.root.destroy()
            except:
                pass
            os._exit(1)
        
        print("[Login] Login successful - continuing with application")

    def configure_hacker_theme(self):
        """Configure light theme colors and fonts (AI Mailer Pro style)"""
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Light theme colors (AI Mailer Pro style)
        self.bg_color = '#ffffff'  # White background
        self.text_color = '#000000'  # Black text
        self.accent_color = '#4da6ff'  # Light blue accent (header banner)
        self.highlight_color = '#66b3ff'  # Lighter blue highlight
        self.error_color = '#dc3545'  # Red for errors
        self.success_color = '#28a745'  # Green for success
        self.warning_color = '#ffc107'  # Orange for warnings
        self.shadow_color = '#f8f9fa'  # Light gray shadow

        # Set white background
        self.root.configure(bg=self.bg_color)

        # Style for all widgets
        self.style.configure('.', 
                           background=self.bg_color,
                           foreground=self.text_color,
            fieldbackground='#ffffff',
            font=('Segoe UI', 10)
        )
        # Notebook tabs
        self.style.configure('TNotebook', background='#ffffff', borderwidth=0)
        self.style.configure('TNotebook.Tab', 
            background='#f8f9fa',
                           foreground=self.text_color,
                           lightcolor=self.accent_color,
            borderwidth=1,
            font=('Segoe UI', 11, 'bold'),
            padding=[12, 6]
        )
        self.style.map('TNotebook.Tab',
            background=[('selected', self.accent_color)],
                      foreground=[('selected', '#ffffff')])
        # Buttons
        self.style.configure('TButton',
            background=self.accent_color,
                          foreground='#ffffff',
                           bordercolor=self.accent_color,
                           focusthickness=3,
            focuscolor=self.accent_color,
            font=('Segoe UI', 10, 'bold'),
            padding=[10, 6],
            relief='flat'
        )
        self.style.map('TButton',
            background=[('active', '#66b3ff')],
                      foreground=[('active', '#ffffff')])
        # Entries and Comboboxes
        self.style.configure('TEntry',
            fieldbackground='#ffffff',
                           foreground=self.text_color,
            insertcolor=self.text_color,
            borderwidth=1,
            relief='solid',
            font=('Segoe UI', 10)
        )
        self.style.configure('TCombobox',
            fieldbackground='#ffffff',
                           foreground=self.text_color,
            background='#ffffff',
            borderwidth=1,
            relief='solid',
            font=('Segoe UI', 10)
        )
        # Scrollbars
        self.style.configure('Vertical.TScrollbar',
            background='#dee2e6',
                           troughcolor='#f8f9fa',
                           arrowcolor=self.text_color)
        # Console font
        self.console_font = ('Consolas', 10)
        
        # Alternate frame style for table rows
        self.style.configure('Alternate.TFrame', background='#f8f9fa')
        
        # Theme state
        self.is_dark_theme = False

    def toggle_theme(self):
        """Toggle between light and dark themes"""
        self.is_dark_theme = not self.is_dark_theme
        
        if self.is_dark_theme:
            # Switch to dark theme
            self.bg_color = '#10131a'
            self.text_color = '#ffffff'
            self.accent_color = '#00ff88'
            self.highlight_color = '#00ffff'
            self.error_color = '#ff4444'
            self.success_color = '#00ff88'
            self.warning_color = '#ffaa00'
        else:
            # Switch to light theme
            self.bg_color = '#ffffff'
            self.text_color = '#000000'
            self.accent_color = '#4da6ff'
            self.highlight_color = '#66b3ff'
            self.error_color = '#dc3545'
            self.success_color = '#28a745'
            self.warning_color = '#ffc107'
        
        # Reconfigure theme
        self.configure_hacker_theme()
        
        # Update header banner
        if hasattr(self, 'toggle_theme_button'):
            self.toggle_theme_button.configure(
                bg=self.highlight_color,
                fg='white'
            )
        
        # Update HTML text area
        if hasattr(self, 'html_text'):
            if self.is_dark_theme:
                self.html_text.configure(
                    bg='#1a1a1a',
                    fg='#ffffff',
                    insertbackground='#ffffff'
                )
            else:
                self.html_text.configure(
                    bg='#ffffff',
                    fg='#000000',
                    insertbackground='#000000'
                )
        
        # Update root background
        if self.is_dark_theme:
            self.root.configure(bg='#10131a')
        else:
            self.root.configure(bg='#ffffff')
        
        # Update header frame and title
        if hasattr(self, 'header_frame'):
            self.header_frame.configure(bg=self.accent_color)
        if hasattr(self, 'title_label'):
            self.title_label.configure(bg=self.accent_color)
        
        # Update radio buttons in HTML type section
        if hasattr(self, 'html_type_var'):
            # Find and update all radio buttons
            for widget in self.root.winfo_children():
                self._update_widget_colors(widget)
        
        # Force update
        self.root.update()
        
        # Show theme change message
        theme_name = "Dark" if self.is_dark_theme else "Light"
        self.log_message(f"🎨 Switched to {theme_name} theme")
    
    def _update_widget_colors(self, widget):
        """Recursively update widget colors for theme change"""
        try:
            if isinstance(widget, tk.Radiobutton):
                widget.configure(
                    bg=self.bg_color,
                    fg=self.text_color,
                    selectcolor=self.accent_color,
                    activebackground=self.bg_color,
                    activeforeground=self.accent_color
                )
            elif isinstance(widget, tk.Label):
                if widget.cget('text') and any(emoji in widget.cget('text') for emoji in ['📋', '🎯', '📧', '📁', '✉️', '📝', '💻', '⚙️', '🎨', '📄', '📎', '🖼️', '📞', '⏱️']):
                    widget.configure(fg=self.accent_color)
                else:
                    widget.configure(fg=self.text_color)
        except:
            pass
        
        # Update child widgets
        for child in widget.winfo_children():
            self._update_widget_colors(child)

    def create_widgets(self):
        """Create all UI elements with proper initialization order"""
        # Header banner (Compact Enterprise style)
        self.header_frame = tk.Frame(self.root, bg=self.accent_color, height=60)
        self.header_frame.pack(fill='x', padx=0, pady=0)
        self.header_frame.pack_propagate(False)
        
        # Set root background to white
        self.root.configure(bg='#ffffff')
        
        # Header title with enterprise styling
        self.title_label = tk.Label(
            self.header_frame, 
            text="AI Mailer Pro - Enterprise Edition", 
            font=('Segoe UI', 22, 'bold'),
            fg='white',
            bg=self.accent_color
        )
        self.title_label.pack(side='left', padx=20, pady=15)
        
        # AWS Connection Status
        if self.aws_connected:
            self.aws_status_label = tk.Label(
                self.header_frame,
                text="🔗 AWS Panel Connected",
                font=('Segoe UI', 10, 'bold'),
                fg='#00ff88',
                bg=self.accent_color
            )
        else:
            self.aws_status_label = tk.Label(
                self.header_frame,
                text="🔴 Local Mode",
                font=('Segoe UI', 10),
                fg='#ffaa00',
                bg=self.accent_color
            )
        self.aws_status_label.pack(side='right', padx=(0, 10), pady=15)
        
        # Toggle theme button with enterprise styling
        self.toggle_theme_button = tk.Button(
            self.header_frame,
            text="🎨 Toggle Theme",
            font=('Segoe UI', 11, 'bold'),
            fg='white',
            bg='#66b3ff',
            relief='raised',
            bd=2,
            command=self.toggle_theme
        )
        self.toggle_theme_button.pack(side='right', padx=20, pady=15)
        
        # Main frame
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Create very small console or remove it
        self.create_mini_console(main_frame)
        
        # Notebook for tabs
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill='both', expand=True)
        
        # Setup tabs - CUSTOM HTML includes template selection; hide duplicate Templates tab
        self.setup_custom_html_tab()
        # self.setup_template_tab()  # Removed from UI to avoid duplication
        self.setup_data_splitter_tab()  # Add Data Splitter tab
        self.setup_smtp_tab()
        self.setup_help_tab()
        
        # Status bar
        self.create_status_bar()
        
        # Ensure window fits on screen
        self.root.update_idletasks()
        self.root.update()

    def create_mini_console(self, parent):
        """Create very small console or popup-style messages"""
        # Create a tiny status bar instead of console
        self.console_text = None  # No console widget
        
        # Create a small status label for important messages
        self.status_label = ttk.Label(
            parent,
            text="Ready",
            font=('Segoe UI', 8, 'bold'),
            foreground=self.highlight_color,
            background=self.bg_color,
            relief='flat',
            padding=2
        )
        self.status_label.pack(fill='x', padx=5, pady=(1, 0))

    def create_status_bar(self):
        """Create status bar with modern look and progress indicator"""
        status_frame = ttk.Frame(self.root)
        status_frame.pack(fill='x', padx=5, pady=(0,5))
        
        # Main status bar
        status_bar = ttk.Label(
            status_frame,
            textvariable=self.status_var,
            relief='sunken',
            anchor='w',
            font=('Segoe UI', 9),
            foreground='#333333',
            background='#f0f0f0',
            borderwidth=1,
            padding=6
        )
        status_bar.pack(side='left', fill='x', expand=True)
        
        # Progress indicator
        self.progress_var = tk.StringVar()
        self.progress_var.set("")
        progress_label = ttk.Label(
            status_frame,
            textvariable=self.progress_var,
            relief='sunken',
            anchor='e',
            font=('Segoe UI', 9, 'bold'),
            foreground='#0066cc',
            background='#e8f4fd',
            borderwidth=1,
            padding=6
        )
        progress_label.pack(side='right', padx=(5, 0))
        
        self.status_var.set("✅ Ready - AI Mailer Pro is ready to send emails")

    def setup_template_tab(self):
        """Template selection tab"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="TEMPLATES")
        
        # Template selection
        ttk.Label(tab, 
                 text="SELECT TEMPLATE:", 
                 font=('Courier', 9, 'bold'),
                 foreground=self.accent_color).pack(pady=(10,5))
        
        self.template_var = tk.StringVar()
        self.template_combo = ttk.Combobox(
            tab,
            textvariable=self.template_var,
            font=('Courier', 9),
            style='TCombobox'
        )
        self.template_combo.pack(fill='x', padx=20, pady=5)
        
        # Template loading section
        template_loading_frame = ttk.Frame(tab)
        template_loading_frame.pack(pady=(5, 0))
        
        # Load available templates
        self.load_templates()
        
        # Refresh templates button
        ttk.Button(
            template_loading_frame,
            text="🔄 REFRESH TEMPLATES",
            command=self.load_templates,
            style='TButton'
        ).pack(side='left', padx=5)
        
        ttk.Button(
            template_loading_frame,
            text="📋 SHOW TEMPLATES",
            command=self.show_loaded_templates,
            style='TButton'
        ).pack(side='left', padx=5)
        
        ttk.Button(
            template_loading_frame,
            text="🧪 TEST PREVIEW",
            command=self.test_preview_with_tags,
            style='TButton'
        ).pack(side='left', padx=5)
        
        # File selection for recipients
        file_frame = ttk.Frame(tab)
        file_frame.pack(pady=(5, 0))
        self.recipient_file_path = tk.StringVar()
        ttk.Button(
            file_frame,
            text="SELECT CSV/TXT FILE",
            command=self.select_recipient_file,
            style='TButton'
        ).pack(side='left', padx=5)
        self.file_label = ttk.Label(file_frame, textvariable=self.recipient_file_path, font=('Courier', 8), foreground=self.highlight_color)
        self.file_label.pack(side='left', padx=5)
        
        # Buttons
        btn_frame = ttk.Frame(tab)
        btn_frame.pack(pady=10)
        
        ttk.Button(
            btn_frame,
            text="PREVIEW TEMPLATE",
            command=self.preview_template,
            style='TButton'
        ).pack(side='left', padx=5)
        
        ttk.Button(
            btn_frame,
            text="TEST TAGS",
            command=self.test_tag_replacement,
            style='TButton'
        ).pack(side='left', padx=5)
        
        ttk.Button(
            btn_frame,
            text="TEST TEMPLATE",
            command=self.test_template_loading,
            style='TButton'
        ).pack(side='left', padx=5)
        
        ttk.Button(
            btn_frame,
            text="👤 TEST SENDER",
            command=self.test_sender_name_replacement,
            style='TButton'
        ).pack(side='left', padx=5)
        
        ttk.Button(
            btn_frame,
            text="🔍 CHECK FROM NAME",
            command=self.check_from_name_field,
            style='TButton'
        ).pack(side='left', padx=5)
        
        ttk.Button(
            btn_frame,
            text="📝 SET TEST NAME",
            command=self.set_test_from_name,
            style='TButton'
        ).pack(side='left', padx=5)
        
        ttk.Button(
            btn_frame,
            text="🔧 CHECK LIBRARIES",
            command=self.check_attachment_libraries,
            style='TButton'
        ).pack(side='left', padx=5)
        
        ttk.Button(
            btn_frame,
            text="👁️ PREVIEW HTML MODE",
            command=self.preview_html_mode,
            style='TButton'
        ).pack(side='left', padx=5)
        
        ttk.Button(
            btn_frame,
            text="LOAD TEMPLATE HTML",
            command=self.load_template_html_to_custom,
            style='TButton'
        ).pack(side='left', padx=5)
        
        self.template_send_button = ttk.Button(
            btn_frame,
            text="SEND EMAILS",
            command=self.send_template_emails_threaded,
            style='TButton'
        )
        self.template_send_button.pack(side='left', padx=5)

        self.template_stop_button = ttk.Button(
            btn_frame,
            text="STOP",
            command=self.stop_sending,
            style='TButton'
        )
        self.template_stop_button.pack(side='left', padx=5)

    def setup_data_splitter_tab(self):
        """Data Splitter tab for splitting large email lists into smaller chunks"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="DATA SPLITTER")
        
        # Create a canvas with scrollbar for better layout
        canvas = tk.Canvas(tab, bg='white', highlightthickness=0)
        scrollbar = ttk.Scrollbar(tab, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Bind mouse wheel to canvas for scrolling
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        # Main container
        main_container = ttk.Frame(scrollable_frame)
        main_container.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Title
        title_label = ttk.Label(
            main_container,
            text="📊 DATA SPLITTER - Split Large Email Lists",
            font=('Courier', 14, 'bold'),
            foreground=self.accent_color
        )
        title_label.pack(pady=(0, 20))
        
        # File Selection Section
        file_section = ttk.LabelFrame(main_container, text="📁 File Selection", style='TButton')
        file_section.pack(fill='x', pady=(0, 10))
        
        file_frame = ttk.Frame(file_section)
        file_frame.pack(fill='x', padx=10, pady=10)
        
        ttk.Label(
            file_frame,
            text="SELECT LARGE CSV/TXT FILE:",
            font=('Segoe UI', 10, 'bold'),
            foreground=self.highlight_color
        ).pack(anchor='w', pady=(0, 5))
        
        file_btn_frame = ttk.Frame(file_frame)
        file_btn_frame.pack(fill='x')
        
        self.splitter_file_path = tk.StringVar()
        ttk.Button(
            file_btn_frame,
            text="📁 BROWSE FILE",
            command=self.select_splitter_file,
            style='TButton'
        ).pack(side='left')
        
        self.splitter_file_label = ttk.Label(
            file_btn_frame,
            textvariable=self.splitter_file_path,
            font=('Segoe UI', 9),
            foreground=self.text_color
        )
        self.splitter_file_label.pack(side='left', padx=(10, 0))
        
        # Split Configuration Section
        config_section = ttk.LabelFrame(main_container, text="⚙️ Split Configuration", style='TButton')
        config_section.pack(fill='x', pady=(0, 10))
        
        config_frame = ttk.Frame(config_section)
        config_frame.pack(fill='x', padx=10, pady=10)
        
        # Split size configuration
        split_frame = ttk.Frame(config_frame)
        split_frame.pack(fill='x', pady=(0, 10))
        
        ttk.Label(
            split_frame,
            text="SPLIT SIZE (emails per file):",
            font=('Courier', 10, 'bold'),
            foreground=self.highlight_color
        ).pack(side='left')
        
        self.split_size_var = tk.IntVar(value=300)
        split_size_entry = ttk.Entry(
            split_frame,
            textvariable=self.split_size_var,
            font=('Courier', 10),
            width=10
        )
        split_size_entry.pack(side='left', padx=(10, 0))
        
        # Output folder configuration
        output_frame = ttk.Frame(config_frame)
        output_frame.pack(fill='x', pady=(0, 10))
        
        ttk.Label(
            output_frame,
            text="OUTPUT FOLDER:",
            font=('Courier', 10, 'bold'),
            foreground=self.highlight_color
        ).pack(side='left')
        
        self.output_folder_var = tk.StringVar()
        # Default to desktop
        desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
        self.output_folder_var.set(desktop_path)
        
        output_entry = ttk.Entry(
            output_frame,
            textvariable=self.output_folder_var,
            font=('Courier', 10),
            width=40
        )
        output_entry.pack(side='left', padx=(10, 10))
        
        ttk.Button(
            output_frame,
            text="📁 BROWSE",
            command=self.select_output_folder,
            style='TButton'
        ).pack(side='left')
        
        # File naming configuration
        naming_frame = ttk.Frame(config_frame)
        naming_frame.pack(fill='x')
        
        ttk.Label(
            naming_frame,
            text="FILE PREFIX:",
            font=('Courier', 10, 'bold'),
            foreground=self.highlight_color
        ).pack(side='left')
        
        self.file_prefix_var = tk.StringVar(value="email_list")
        prefix_entry = ttk.Entry(
            naming_frame,
            textvariable=self.file_prefix_var,
            font=('Courier', 10),
            width=20
        )
        prefix_entry.pack(side='left', padx=(10, 0))
        
        ttk.Label(
            naming_frame,
            text="(files will be named: prefix_001.txt, prefix_002.txt, etc.)",
            font=('Segoe UI', 8),
            foreground=self.text_color
        ).pack(side='left', padx=(10, 0))
        
        # Test Email Configuration Section
        test_email_section = ttk.LabelFrame(main_container, text="📧 Test Email Configuration", style='TButton')
        test_email_section.pack(fill='x', pady=(0, 10))
        
        test_email_frame = ttk.Frame(test_email_section)
        test_email_frame.pack(fill='x', padx=10, pady=10)
        
        # Top Email Section
        top_email_frame = ttk.Frame(test_email_frame)
        top_email_frame.pack(fill='x', pady=(0, 10))
        
        ttk.Label(
            top_email_frame,
            text="TOP EMAIL (add at beginning of each file):",
            font=('Segoe UI', 10, 'bold'),
            foreground=self.highlight_color
        ).pack(anchor='w', pady=(0, 5))
        
        top_email_input_frame = ttk.Frame(top_email_frame)
        top_email_input_frame.pack(fill='x')
        
        self.top_email_var = tk.StringVar()
        top_email_entry = ttk.Entry(
            top_email_input_frame,
            textvariable=self.top_email_var,
            font=('Segoe UI', 10),
            width=40
        )
        top_email_entry.pack(side='left', padx=(0, 10))
        
        ttk.Button(
            top_email_input_frame,
            text="📁 LOAD FROM FILE",
            command=self.load_top_email_from_file,
            style='TButton'
        ).pack(side='left')
        
        # Bottom Email Section
        bottom_email_frame = ttk.Frame(test_email_frame)
        bottom_email_frame.pack(fill='x', pady=(0, 10))
        
        ttk.Label(
            bottom_email_frame,
            text="BOTTOM EMAIL (add at end of each file):",
            font=('Segoe UI', 10, 'bold'),
            foreground=self.highlight_color
        ).pack(anchor='w', pady=(0, 5))
        
        bottom_email_input_frame = ttk.Frame(bottom_email_frame)
        bottom_email_input_frame.pack(fill='x')
        
        self.bottom_email_var = tk.StringVar()
        bottom_email_entry = ttk.Entry(
            bottom_email_input_frame,
            textvariable=self.bottom_email_var,
            font=('Segoe UI', 10),
            width=40
        )
        bottom_email_entry.pack(side='left', padx=(0, 10))
        
        ttk.Button(
            bottom_email_input_frame,
            text="📁 LOAD FROM FILE",
            command=self.load_bottom_email_from_file,
            style='TButton'
        ).pack(side='left')
        
        # Test Email Interval Section
        interval_frame = ttk.Frame(test_email_frame)
        interval_frame.pack(fill='x')
        
        ttk.Label(
            interval_frame,
            text="ADD TEST EMAIL EVERY (emails):",
            font=('Segoe UI', 10, 'bold'),
            foreground=self.highlight_color
        ).pack(side='left')
        
        self.test_email_interval_var = tk.IntVar(value=50)
        interval_entry = ttk.Entry(
            interval_frame,
            textvariable=self.test_email_interval_var,
            font=('Segoe UI', 10),
            width=10
        )
        interval_entry.pack(side='left', padx=(10, 0))
        
        ttk.Label(
            interval_frame,
            text="(0 = no test emails)",
            font=('Segoe UI', 8),
            foreground=self.text_color
        ).pack(side='left', padx=(10, 0))
        
        # Additional Email Options Section
        additional_section = ttk.LabelFrame(main_container, text="➕ Additional Email Options", style='TButton')
        additional_section.pack(fill='x', pady=(0, 10))
        
        additional_frame = ttk.Frame(additional_section)
        additional_frame.pack(fill='x', padx=10, pady=10)
        
        # Add Top Emails Section
        add_top_frame = ttk.Frame(additional_frame)
        add_top_frame.pack(fill='x', pady=(0, 8))
        
        ttk.Label(
            add_top_frame,
            text="📤 ADD TOP EMAILS (beginning of each file):",
            font=('Segoe UI', 9, 'bold'),
            foreground=self.highlight_color
        ).pack(anchor='w', pady=(0, 3))
        
        add_top_input_frame = ttk.Frame(add_top_frame)
        add_top_input_frame.pack(fill='x')
        
        self.add_top_file_path = tk.StringVar()
        add_top_file_entry = ttk.Entry(
            add_top_input_frame,
            textvariable=self.add_top_file_path,
            font=('Segoe UI', 9),
            width=35
        )
        add_top_file_entry.pack(side='left', padx=(0, 8))
        
        ttk.Button(
            add_top_input_frame,
            text="📁 SELECT",
            command=self.select_add_top_file,
            style='TButton'
        ).pack(side='left')
        
        # Add Bottom Emails Section
        add_bottom_frame = ttk.Frame(additional_frame)
        add_bottom_frame.pack(fill='x', pady=(0, 8))
        
        ttk.Label(
            add_bottom_frame,
            text="📥 ADD BOTTOM EMAILS (end of each file):",
            font=('Segoe UI', 9, 'bold'),
            foreground=self.highlight_color
        ).pack(anchor='w', pady=(0, 3))
        
        add_bottom_input_frame = ttk.Frame(add_bottom_frame)
        add_bottom_input_frame.pack(fill='x')
        
        self.add_bottom_file_path = tk.StringVar()
        add_bottom_file_entry = ttk.Entry(
            add_bottom_input_frame,
            textvariable=self.add_bottom_file_path,
            font=('Segoe UI', 9),
            width=35
        )
        add_bottom_file_entry.pack(side='left', padx=(0, 8))
        
        ttk.Button(
            add_bottom_input_frame,
            text="📁 SELECT",
            command=self.select_add_bottom_file,
            style='TButton'
        ).pack(side='left')
        
        # Add After Every X Section
        add_after_frame = ttk.Frame(additional_frame)
        add_after_frame.pack(fill='x', pady=(0, 8))
        
        ttk.Label(
            add_after_frame,
            text="🔄 ADD AFTER EVERY X EMAILS:",
            font=('Segoe UI', 9, 'bold'),
            foreground=self.highlight_color
        ).pack(anchor='w', pady=(0, 3))
        
        add_after_input_frame = ttk.Frame(add_after_frame)
        add_after_input_frame.pack(fill='x')
        
        self.add_after_file_path = tk.StringVar()
        add_after_file_entry = ttk.Entry(
            add_after_input_frame,
            textvariable=self.add_after_file_path,
            font=('Segoe UI', 9),
            width=25
        )
        add_after_file_entry.pack(side='left', padx=(0, 8))
        
        ttk.Button(
            add_after_input_frame,
            text="📁 SELECT",
            command=self.select_add_after_file,
            style='TButton'
        ).pack(side='left', padx=(0, 8))
        
        ttk.Label(
            add_after_input_frame,
            text="EVERY:",
            font=('Segoe UI', 9, 'bold'),
            foreground=self.highlight_color
        ).pack(side='left', padx=(8, 3))
        
        self.add_after_interval_var = tk.IntVar(value=50)
        add_after_interval_entry = ttk.Entry(
            add_after_input_frame,
            textvariable=self.add_after_interval_var,
            font=('Segoe UI', 9),
            width=6
        )
        add_after_interval_entry.pack(side='left', padx=(0, 3))
        
        ttk.Label(
            add_after_input_frame,
            text="emails",
            font=('Segoe UI', 9),
            foreground=self.text_color
        ).pack(side='left')
        
        # Action Section
        action_section = ttk.LabelFrame(main_container, text="🎯 Actions", style='TButton')
        action_section.pack(fill='x', pady=(0, 10))
        
        action_frame = ttk.Frame(action_section)
        action_frame.pack(fill='x', padx=10, pady=10)
        
        # Preview button
        ttk.Button(
            action_frame,
            text="👁️ PREVIEW SPLIT",
            command=self.preview_split,
            style='TButton'
        ).pack(side='left', padx=(0, 10))
        
        # Split button
        self.split_button = tk.Button(
            action_frame,
            text="✂️ SPLIT DATA",
            command=self.split_data,
            font=('Courier', 12, 'bold'),
            bg='#00FF00',
            fg='#000000',
            relief='raised',
            bd=3,
            padx=20,
            pady=8
        )
        self.split_button.pack(side='left', padx=(0, 10))
        
        # Clear button
        ttk.Button(
            action_frame,
            text="🗑️ CLEAR",
            command=self.clear_splitter,
            style='TButton'
        ).pack(side='left')
        
        # Status Section
        status_section = ttk.LabelFrame(main_container, text="📊 Status & Preview", style='TButton')
        status_section.pack(fill='both', expand=True)
        
        status_frame = ttk.Frame(status_section)
        status_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Status text area
        self.splitter_status_text = scrolledtext.ScrolledText(
            status_frame,
            height=8,
            font=('Courier', 9),
            bg='#1a1a1a',
            fg=self.text_color,
            insertbackground=self.text_color,
            selectbackground=self.accent_color
        )
        self.splitter_status_text.pack(fill='both', expand=True)
        
        # Initial status message
        self.splitter_status_text.insert('1.0', "Ready to split data. Select a file and configure split settings.\n")
        self.splitter_status_text.config(state='disabled')

    def load_templates(self):
        """Load available templates from templates directory"""
        try:
            templates = []
            # Try multiple possible template locations for both development and executable
            template_paths = [
                "templates",  # Current directory
                os.path.join(os.path.dirname(__file__), "templates"),  # Script directory
                os.path.join(os.getcwd(), "templates"),  # Working directory
                os.path.join(os.path.dirname(sys.executable), "templates"),  # Executable directory
                os.path.join(os.path.dirname(sys.executable), "..", "templates"),  # Parent of executable
                os.path.join(os.path.dirname(sys.executable), "..", "..", "templates"),  # Grandparent of executable
                # Additional paths for executable
                os.path.join(os.path.dirname(sys.executable), "templates"),
                os.path.join(os.path.dirname(sys.executable), "..", "templates"),
                os.path.join(os.path.dirname(sys.executable), "..", "..", "templates"),
                # Fallback paths
                ".",
                "..",
                "../.."
            ]
            
            # Debug: Show all paths being checked
            self.thread_safe_log_message("🔍 Checking template paths:")
            for path in template_paths:
                exists = os.path.exists(path)
                self.thread_safe_log_message(f"  {'✅' if exists else '❌'} {path}")
            
            for template_path in template_paths:
                if os.path.exists(template_path):
                    self.thread_safe_log_message(f"🔍 Checking template directory: {template_path}")
                    try:
                        for f in os.listdir(template_path):
                            if f.endswith(".py") and not f.startswith('_'):
                                template_name = f[:-3]  # Remove .py extension
                                templates.append(template_name)
                                self.thread_safe_log_message(f"✅ Found template: {template_name}")
                    except Exception as e:
                        self.thread_safe_log_message(f"⚠️ Error reading {template_path}: {e}")
                        continue
            
            # Remove duplicates while preserving order
            unique_templates = []
            for template in templates:
                if template not in unique_templates:
                    unique_templates.append(template)
            
            self.template_combo['values'] = unique_templates
            if unique_templates:
                self.template_combo.current(0)
                self.thread_safe_log_message(f"🎉 Templates loaded successfully! Found {len(unique_templates)} templates")
                # Show all template names
                template_names = unique_templates[:10]  # Show first 10
                self.thread_safe_log_message(f"📋 Available templates: {', '.join(template_names)}{'...' if len(unique_templates) > 10 else ''}")
            else:
                self.thread_safe_log_message("❌ No templates found in any template directory", is_error=True)
                # Create a test template for debugging
                self.thread_safe_log_message("🔧 Creating test template for debugging...")
                try:
                    test_template = "Test_Template"
                    templates.append(test_template)
                    self.template_combo['values'] = [test_template]
                    self.template_combo.current(0)
                    self.thread_safe_log_message("✅ Test template created for debugging")
                except Exception as e:
                    self.thread_safe_log_message(f"⚠️ Could not create test template: {e}")
        except Exception as e:
            self.thread_safe_log_message(f"❌ Error loading templates: {str(e)}", is_error=True)

    def setup_smtp_tab(self):
        """Multiple SMTP configuration tab with rotation and limits"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="SMTP CONFIG")
        # SMTP Management Section
        management_frame = ttk.LabelFrame(tab, text="SMTP Management", style='TButton')
        management_frame.pack(fill='x', padx=20, pady=(10,5))
        
        # SMTP List Frame - 10 fixed rows
        self.smtp_list_frame = ttk.Frame(management_frame)
        self.smtp_list_frame.pack(fill='x', padx=5, pady=5)
        
        # Create 10 fixed SMTP rows
        self.create_fixed_smtp_rows()
        
        # Test Button
        test_frame = ttk.Frame(tab)
        test_frame.pack(fill='x', padx=20, pady=(15,15))
        
        # Create a more prominent test button
        test_button = ttk.Button(test_frame, text="TEST ALL CONNECTIONS", 
                                command=self.test_all_smtp, style='TButton')
        test_button.pack(anchor='center')
        
        # Add save/load buttons
        button_frame = ttk.Frame(tab)
        button_frame.pack(fill='x', padx=20, pady=(10,10))
        
        save_button = ttk.Button(button_frame, text="💾 SAVE CONFIG", 
                                command=self.save_smtp_configs, style='TButton')
        save_button.pack(side='left', padx=(0,10))
        
        load_button = ttk.Button(button_frame, text="📂 LOAD CONFIG", 
                                command=self.load_smtp_configs, style='TButton')
        load_button.pack(side='left', padx=(0,10))
        
        # AWS Panel sync buttons
        if self.aws_connected:
            sync_button = ttk.Button(button_frame, text="⬇️ SYNC FROM AWS", 
                                    command=self.sync_with_aws_panel, style='TButton')
            sync_button.pack(side='left', padx=(0,10))
            
            upload_button = ttk.Button(button_frame, text="⬆️ UPLOAD TO AWS", 
                                     command=self.upload_to_aws_panel, style='TButton')
            upload_button.pack(side='left')
        
        # Add some spacing and visual separation
        separator = ttk.Separator(tab, orient='horizontal')
        separator.pack(fill='x', padx=20, pady=(10,5))


    

    
    def update_smtp_config(self, index, key, value):
        """Update SMTP configuration value"""
        if 0 <= index < len(self.smtp_configs):
            self.smtp_configs[index][key] = value
            
            # Update the sent_today label display
            if hasattr(self, 'smtp_row_widgets') and index < len(self.smtp_row_widgets):
                sent_label = self.smtp_row_widgets[index]['sent_today']
                sent_label.config(text=f"{self.smtp_configs[index].get('sent_today', 0)}")
    

    
    def get_next_available_smtp(self):
        """Get next available SMTP configuration for sending"""
        if not self.smtp_rotation_enabled:
            # Return first enabled SMTP
            for i, config in enumerate(self.smtp_configs):
                if config.get('enabled', True):
                    return config, i
            return None, None
        
        # Check daily limits and rotate
        today = datetime.date.today().isoformat()
        
        # Reset daily counts if it's a new day
        for config in self.smtp_configs:
            if config.get('last_reset') != today:
                config['sent_today'] = 0
                config['last_reset'] = today
        
        # Find next available SMTP
        for i in range(len(self.smtp_configs)):
            config = self.smtp_configs[self.current_smtp_index]
            if config.get('enabled', True) and config.get('sent_today', 0) < config.get('daily_limit', 500):
                return config, self.current_smtp_index
            
            # Move to next SMTP
            self.current_smtp_index = (self.current_smtp_index + 1) % len(self.smtp_configs)
        
        return None, None  # No available SMTPs
    
    def create_fixed_smtp_rows(self):
        """Create 3 SMTP configuration rows with individual subject and file fields"""
        # Ensure we have 3 SMTP configs
        while len(self.smtp_configs) < 3:
            new_config = {
                'server': 'smtp.gmail.com',
                'port': 587,
                'username': '',
                'password': '',
                'from_name': f'Ghost Mailer {len(self.smtp_configs) + 1}',
                'daily_limit': 500,
                'sent_today': 0,
                'last_reset': datetime.date.today().isoformat(),
                'enabled': True,
                'subject': '',  # Individual subject for each SMTP
                'recipient_file': ''  # Individual file for each SMTP
            }
            self.smtp_configs.append(new_config)
        
        # Create a main table frame
        table_frame = ttk.Frame(self.smtp_list_frame)
        table_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Configure grid weights for the entire table
        column_weights = [1, 3, 2, 3, 2, 3, 3, 3, 2, 2, 1, 1, 1, 1, 1, 1, 1]
        for i, weight in enumerate(column_weights):
            table_frame.columnconfigure(i, weight=weight)
        
        # Create header row
        headers = ['SMTP', 'Server', 'Port', 'Email', 'Password', 'From Name', 'Subject', 'File', 'Daily Limit', 'Sent Today', 'Status', 'Test', 'Reset', 'Start', 'Pause', 'Resume', 'Stop']
        
        for i, header in enumerate(headers):
            header_label = ttk.Label(table_frame, text=header, font=('Segoe UI', 8, 'bold'), 
                     foreground=self.accent_color, relief='solid', borderwidth=1)
            header_label.grid(row=0, column=i, padx=1, pady=1, sticky='ew')
        
        # Create SMTP rows based on current configs
        self.smtp_row_widgets = []
        for row_num in range(len(self.smtp_configs)):
            row_widgets = self.create_single_smtp_row(table_frame, row_num + 1)
            self.smtp_row_widgets.append(row_widgets)
    
        # Add SMTP button
        add_smtp_btn = ttk.Button(table_frame, text="➕ Add SMTP", 
                                 command=self.add_smtp_row, style='TButton')
        add_smtp_btn.grid(row=len(self.smtp_configs) + 1, column=0, columnspan=17, pady=10, sticky='ew')
    
    def create_single_smtp_row(self, table_frame, row_num):
        """Create a single SMTP row with all fields including subject and file"""
        config_index = row_num - 1  # Convert to 0-based index
        
        # SMTP number
        smtp_label = ttk.Label(table_frame, text=f"{row_num}", font=('Segoe UI', 8, 'bold'),
                              relief='solid', borderwidth=1)
        smtp_label.grid(row=row_num, column=0, padx=1, pady=1, sticky='ew')
        
        # Server
        server_entry = ttk.Entry(table_frame, font=('Segoe UI', 8))
        server_entry.grid(row=row_num, column=1, padx=1, pady=1, sticky='ew')
        server_entry.insert(0, self.smtp_configs[config_index].get('server', ''))
        server_entry.bind('<KeyRelease>', lambda e, r=config_index: self.update_smtp_config(r, 'server', e.widget.get()))
        
        # Port
        port_entry = ttk.Entry(table_frame, font=('Segoe UI', 8))
        port_entry.grid(row=row_num, column=2, padx=1, pady=1, sticky='ew')
        port_entry.insert(0, str(self.smtp_configs[config_index].get('port', '')))
        port_entry.bind('<KeyRelease>', lambda e, r=config_index: self.update_smtp_config(r, 'port', int(e.widget.get()) if e.widget.get().isdigit() else 587))
        
        # Email
        email_entry = ttk.Entry(table_frame, font=('Segoe UI', 8))
        email_entry.grid(row=row_num, column=3, padx=1, pady=1, sticky='ew')
        email_entry.insert(0, self.smtp_configs[config_index].get('username', ''))
        email_entry.bind('<KeyRelease>', lambda e, r=config_index: self.update_smtp_config(r, 'username', e.widget.get()))
        
        # Password
        password_entry = ttk.Entry(table_frame, font=('Segoe UI', 8), show='*')
        password_entry.grid(row=row_num, column=4, padx=1, pady=1, sticky='ew')
        password_entry.insert(0, self.smtp_configs[config_index].get('password', ''))
        password_entry.bind('<KeyRelease>', lambda e, r=config_index: self.update_smtp_config(r, 'password', e.widget.get()))
        
        # From Name
        fromname_entry = ttk.Entry(table_frame, font=('Segoe UI', 8))
        fromname_entry.grid(row=row_num, column=5, padx=1, pady=1, sticky='ew')
        fromname_entry.insert(0, self.smtp_configs[config_index].get('from_name', ''))
        fromname_entry.bind('<KeyRelease>', lambda e, r=config_index: self.update_smtp_config(r, 'from_name', e.widget.get()))
        
        # Subject (Individual for each SMTP)
        subject_entry = ttk.Entry(table_frame, font=('Segoe UI', 8))
        subject_entry.grid(row=row_num, column=6, padx=1, pady=1, sticky='ew')
        subject_entry.insert(0, self.smtp_configs[config_index].get('subject', ''))
        subject_entry.bind('<KeyRelease>', lambda e, r=config_index: self.update_smtp_config(r, 'subject', e.widget.get()))
        
        # File (Individual for each SMTP)
        file_frame = ttk.Frame(table_frame)
        file_frame.grid(row=row_num, column=7, padx=1, pady=1, sticky='ew')
        
        file_btn = ttk.Button(file_frame, text="📁", width=3,
                              command=lambda r=config_index: self.select_smtp_file(r))
        file_btn.pack(side='left', fill='x', expand=True)
        
        file_label = ttk.Label(file_frame, text=self.smtp_configs[config_index].get('recipient_file', '')[:20] or 'No file', 
                              font=('Segoe UI', 7), foreground=self.highlight_color)
        file_label.pack(side='left', fill='x', expand=True)
        
        # Daily Limit
        limit_entry = ttk.Entry(table_frame, font=('Segoe UI', 8))
        limit_entry.grid(row=row_num, column=8, padx=1, pady=1, sticky='ew')
        limit_entry.insert(0, str(self.smtp_configs[config_index].get('daily_limit', 500)))
        limit_entry.bind('<KeyRelease>', lambda e, r=config_index: self.update_smtp_config(r, 'daily_limit', int(e.widget.get()) if e.widget.get().isdigit() else 500))
        
        # Sent Today (read-only)
        sent_label = ttk.Label(table_frame, text=f"{self.smtp_configs[config_index].get('sent_today', 0)}", 
                              font=('Segoe UI', 8), foreground=self.highlight_color,
                              relief='solid', borderwidth=1)
        sent_label.grid(row=row_num, column=9, padx=1, pady=1, sticky='ew')
        
        # Status (Enabled/Disabled)
        status_var = tk.BooleanVar(value=self.smtp_configs[config_index].get('enabled', True))
        status_cb = ttk.Checkbutton(table_frame, text="✓", variable=status_var, 
                                   command=lambda r=config_index, var=status_var: self.update_smtp_config(r, 'enabled', var.get()))
        status_cb.grid(row=row_num, column=10, padx=1, pady=1, sticky='ew')
        
        # Test Connection Button
        test_btn = ttk.Button(table_frame, text="🔍", width=3,
                              command=lambda r=config_index: self.test_smtp_connection(r))
        test_btn.grid(row=row_num, column=11, padx=1, pady=1, sticky='ew')
        
        # Reset Count Button
        reset_btn = ttk.Button(table_frame, text="🔄", width=3,
                               command=lambda r=config_index: self.reset_smtp_count(r))
        reset_btn.grid(row=row_num, column=12, padx=1, pady=1, sticky='ew')
        
        # Start Button
        start_btn = ttk.Button(table_frame, text="▶️", width=3,
                               command=lambda r=config_index: self.start_smtp_sending(r))
        start_btn.grid(row=row_num, column=13, padx=1, pady=1, sticky='ew')
        
        # Pause Button
        pause_btn = ttk.Button(table_frame, text="⏸️", width=3,
                               command=lambda r=config_index: self.pause_smtp_sending(r))
        pause_btn.grid(row=row_num, column=14, padx=1, pady=1, sticky='ew')
        
        # Resume Button
        resume_btn = ttk.Button(table_frame, text="▶️", width=3,
                                command=lambda r=config_index: self.resume_smtp_sending(r))
        resume_btn.grid(row=row_num, column=15, padx=1, pady=1, sticky='ew')
        
        # Stop Button
        stop_btn = ttk.Button(table_frame, text="⏹️", width=3,
                              command=lambda r=config_index: self.stop_smtp_sending(r))
        stop_btn.grid(row=row_num, column=16, padx=1, pady=1, sticky='ew')
        
        # Store references for updates
        return {
            'server': server_entry,
            'port': port_entry,
            'username': email_entry,
            'password': password_entry,
            'from_name': fromname_entry,
            'subject': subject_entry,
            'recipient_file': file_label,
            'file_btn': file_btn,
            'daily_limit': limit_entry,
            'sent_today': sent_label,
            'enabled': status_cb,
            'test_btn': test_btn,
            'reset_btn': reset_btn,
            'start_btn': start_btn,
            'pause_btn': pause_btn,
            'resume_btn': resume_btn,
            'stop_btn': stop_btn
        }
    
    def test_smtp_connection(self, smtp_index):
        """Test connection for a specific SMTP configuration"""
        try:
            config = self.smtp_configs[smtp_index]
            
            if not config.get('enabled', True):
                messagebox.showwarning("SMTP Disabled", f"SMTP {smtp_index + 1} is disabled. Enable it first.")
                return
            
            # Validate required fields
            if not config.get('server') or not config.get('username') or not config.get('password'):
                messagebox.showerror("Missing Info", f"SMTP {smtp_index + 1}: Please fill server, username, and password.")
                return
            
            self.log_message(f"🔍 Testing SMTP {smtp_index + 1} connection...")
            
            # Test connection in a separate thread
            def test_connection():
                try:
                    import smtplib
                    from email.mime.text import MIMEText
                    
                    # Create test message
                    msg = MIMEText("This is a test email from AI Mailer Pro.")
                    msg['Subject'] = "SMTP Test - AI Mailer Pro"
                    msg['From'] = f"{config.get('from_name', 'Test')} <{config.get('username')}>"
                    msg['To'] = config.get('username')  # Send to self for testing
                    
                    # Connect to SMTP server
                    server = smtplib.SMTP(config.get('server'), config.get('port', 587))
                    server.starttls()
                    server.login(config.get('username'), config.get('password'))
                    
                    # Send test email
                    server.send_message(msg)
                    server.quit()
                    
                    # Update UI on main thread
                    self.root.after(0, lambda: self.smtp_test_success(smtp_index))
                    
                except Exception as e:
                    # Update UI on main thread
                    self.root.after(0, lambda: self.smtp_test_failed(smtp_index, str(e)))
            
            # Start test thread
            threading.Thread(target=test_connection, daemon=True).start()
            
        except Exception as e:
            self.log_message(f"❌ Error testing SMTP {smtp_index + 1}: {str(e)}", is_error=True)

    def smtp_test_success(self, smtp_index):
        """Handle successful SMTP test"""
        self.log_message(f"✅ SMTP {smtp_index + 1} connection test successful!")
        messagebox.showinfo("Connection Test", f"SMTP {smtp_index + 1} connection test successful!\n\nServer: {self.smtp_configs[smtp_index].get('server')}\nPort: {self.smtp_configs[smtp_index].get('port')}")

    def smtp_test_failed(self, smtp_index, error_msg):
        """Handle failed SMTP test"""
        self.log_message(f"❌ SMTP {smtp_index + 1} connection test failed: {error_msg}", is_error=True)
        messagebox.showerror("Connection Test Failed", f"SMTP {smtp_index + 1} connection test failed!\n\nError: {error_msg}")

    def reset_smtp_count(self, smtp_index):
        """Reset sent count for a specific SMTP configuration"""
        try:
            config = self.smtp_configs[smtp_index]
            
            # Ask for confirmation
            result = messagebox.askyesno("Reset Count", 
                                        f"Reset sent count for SMTP {smtp_index + 1}?\n\nCurrent count: {config.get('sent_today', 0)}")
            
            if result:
                config['sent_today'] = 0
                config['last_reset'] = datetime.date.today().isoformat()
                
                # Update the display
                self.update_smtp_display()
                
                self.log_message(f"🔄 SMTP {smtp_index + 1} sent count reset to 0")
                messagebox.showinfo("Reset Complete", f"SMTP {smtp_index + 1} sent count has been reset to 0.")
                
        except Exception as e:
            self.log_message(f"❌ Error resetting SMTP {smtp_index + 1} count: {str(e)}", is_error=True)

    def update_smtp_display(self, smtp_index=None):
        """Update the SMTP display with current counts"""
        try:
            if smtp_index is not None:
                # Update specific SMTP row
                if smtp_index < len(self.smtp_row_widgets) and smtp_index < len(self.smtp_configs):
                    row_widgets = self.smtp_row_widgets[smtp_index]
                    config = self.smtp_configs[smtp_index]
                    if 'sent_today' in row_widgets:
                        sent_label = row_widgets['sent_today']
                        sent_label.config(text=f"{config.get('sent_today', 0)}")
            else:
                # Update all SMTP rows
                for i, row_widgets in enumerate(self.smtp_row_widgets):
                    if i < len(self.smtp_configs):
                        config = self.smtp_configs[i]
                        if 'sent_today' in row_widgets:
                            sent_label = row_widgets['sent_today']
                            sent_label.config(text=f"{config.get('sent_today', 0)}")
        except Exception as e:
            self.log_message(f"Error updating SMTP display: {str(e)}", is_error=True)
    
    def add_smtp_row(self):
        """Add a new SMTP row (up to 10 total)"""
        try:
            if len(self.smtp_configs) >= 10:
                messagebox.showwarning("Limit Reached", "Maximum 10 SMTP configurations allowed!")
                return
            
            # Add new config
            new_config = {
                'server': 'smtp.gmail.com',
                'port': 587,
                'username': '',
                'password': '',
                'from_name': f'Ghost Mailer {len(self.smtp_configs) + 1}',
                'daily_limit': 500,
                'sent_today': 0,
                'last_reset': datetime.date.today().isoformat(),
                'enabled': True,
                'subject': '',
                'recipient_file': ''
            }
            self.smtp_configs.append(new_config)
            
            # Refresh the display
            self.refresh_smtp_display()
            self.log_message(f"✅ Added SMTP {len(self.smtp_configs)}")
            
        except Exception as e:
            self.log_message(f"❌ Error adding SMTP: {str(e)}", is_error=True)
    
    def refresh_smtp_display(self):
        """Refresh the entire SMTP display"""
        try:
            # Clear existing widgets
            for widget in self.smtp_list_frame.winfo_children():
                widget.destroy()
            
            # Recreate the display
            self.create_fixed_smtp_rows()
            
            # Save the updated configs
            self.save_smtp_configs()
            
        except Exception as e:
            self.log_message(f"❌ Error refreshing SMTP display: {str(e)}", is_error=True)
    
    def start_smtp_sending(self, smtp_index):
        """Start sending emails for a specific SMTP"""
        try:
            config = self.smtp_configs[smtp_index]
            
            if not config.get('enabled', True):
                messagebox.showwarning("SMTP Disabled", f"SMTP {smtp_index + 1} is disabled. Enable it first.")
                return
            
            if not config.get('subject') or not config.get('recipient_file'):
                messagebox.showerror("Missing Info", f"SMTP {smtp_index + 1}: Please fill subject and recipient file.")
                return
            
            self.log_message(f"🚀 Starting SMTP {smtp_index + 1} sending...")
            
            # Start individual SMTP sending thread
            thread = threading.Thread(target=self._send_smtp_individual_thread, args=(smtp_index,))
            thread.daemon = True
            thread.start()
            
        except Exception as e:
            self.log_message(f"❌ Error starting SMTP {smtp_index + 1}: {str(e)}", is_error=True)
    
    def pause_smtp_sending(self, smtp_index):
        """Pause sending emails for a specific SMTP"""
        try:
            self.log_message(f"⏸️ Pausing SMTP {smtp_index + 1} sending...")
            # TODO: Implement individual SMTP pause logic
            
        except Exception as e:
            self.log_message(f"❌ Error pausing SMTP {smtp_index + 1}: {str(e)}", is_error=True)
    
    def resume_smtp_sending(self, smtp_index):
        """Resume sending emails for a specific SMTP"""
        try:
            self.log_message(f"▶️ Resuming SMTP {smtp_index + 1} sending...")
            # TODO: Implement individual SMTP resume logic
            
        except Exception as e:
            self.log_message(f"❌ Error resuming SMTP {smtp_index + 1}: {str(e)}", is_error=True)
    
    def stop_smtp_sending(self, smtp_index):
        """Stop sending emails for a specific SMTP"""
        try:
            self.log_message(f"⏹️ Stopping SMTP {smtp_index + 1} sending...")
            # TODO: Implement individual SMTP stop logic
            
        except Exception as e:
            self.log_message(f"❌ Error stopping SMTP {smtp_index + 1}: {str(e)}", is_error=True)
    
    def select_smtp_file(self, smtp_index):
        """Select CSV/TXT file for a specific SMTP"""
        try:
            file_path = filedialog.askopenfilename(
                title=f"Select CSV/TXT File for SMTP {smtp_index + 1}",
                filetypes=[("CSV files", "*.csv"), ("Text files", "*.txt"), ("All files", "*.*")]
            )
            
            if file_path:
                # Update the config
                self.smtp_configs[smtp_index]['recipient_file'] = file_path
                
                # Update the display
                if smtp_index < len(self.smtp_row_widgets):
                    row_widgets = self.smtp_row_widgets[smtp_index]
                    if 'recipient_file' in row_widgets:
                        file_label = row_widgets['recipient_file']
                        file_label.config(text=file_path[:20] if len(file_path) > 20 else file_path)
                
                # Save configs
                self.save_smtp_configs()
                
                self.log_message(f"✅ File selected for SMTP {smtp_index + 1}: {file_path}")
                
        except Exception as e:
            self.log_message(f"❌ Error selecting file for SMTP {smtp_index + 1}: {str(e)}", is_error=True)
    
    def _send_smtp_individual_thread(self, smtp_index):
        """Send emails for a specific SMTP in a separate thread"""
        try:
            config = self.smtp_configs[smtp_index]
            
            self.thread_safe_log_message(f"=== STARTING SMTP {smtp_index + 1} EMAIL SENDING ===")
            
            # Load recipients from this SMTP's file
            recipients = []
            if config.get('recipient_file'):
                try:
                    recipient_file = config['recipient_file']
                    if recipient_file.endswith('.csv'):
                        import pandas as pd
                        df = pd.read_csv(recipient_file)
                        if len(df.columns) == 1:
                            recipients = df.iloc[:, 0].tolist()  # Single column
                        else:
                            recipients = df.iloc[:, 0].tolist()  # First column
                    else:  # .txt file
                        with open(recipient_file, 'r') as f:
                            recipients = [line.strip() for line in f if line.strip()]
                    
                    self.thread_safe_log_message(f"✅ Loaded {len(recipients)} recipients from {recipient_file}")
                except Exception as e:
                    self.thread_safe_show_error("Error", f"Failed to read recipient file: {str(e)}")
                    self.thread_safe_log_message(f"Failed to read recipient file: {str(e)}", is_error=True)
                    return
            else:
                self.thread_safe_show_error("Error", "No recipient file configured for SMTP {smtp_index + 1}!")
                self.thread_safe_log_message("❌ No recipient file configured", is_error=True)
                return
            
            # Get SMTP settings
            smtp_username = config['username'].strip()
            smtp_password = config['password'].strip()
            smtp_server = config['server'].strip()
            smtp_port = int(config['port'])
            subject = config.get('subject', 'Email from AI Mailer Pro')
            
            self.thread_safe_log_message("=== SMTP SETTINGS ===")
            self.thread_safe_log_message(f"Server: {smtp_server}")
            self.thread_safe_log_message(f"Port: {smtp_port}")
            self.thread_safe_log_message(f"Username: {smtp_username}")
            self.thread_safe_log_message(f"Subject: {subject}")
            self.thread_safe_log_message(f"Daily Limit: {config.get('sent_today', 0)}/{config.get('daily_limit', 500)}")
            
            if not all([smtp_username, smtp_password, smtp_server, smtp_port]):
                self.thread_safe_show_error("Error", f"SMTP {smtp_index + 1} settings not configured!")
                self.thread_safe_log_message("❌ SMTP settings not configured", is_error=True)
                return
            
            # Get HTML content from custom HTML tab
            html_content = self.html_text.get('1.0', tk.END).strip()
            if not html_content:
                self.thread_safe_show_error("Error", "Please enter HTML content in Custom HTML tab!")
                self.thread_safe_log_message("❌ HTML content missing", is_error=True)
                return
            
            # Get HTML type selection from Custom HTML tab
            html_type = self.custom_html_as_var.get()
            self.thread_safe_log_message(f"🔍 HTML Type Selected: '{html_type}'")
            self.thread_safe_log_message(f"🔍 Expected value: 'PDF Attachment'")
            self.thread_safe_log_message(f"🔍 Match: {html_type == 'PDF Attachment'}")
            
            # Get body text from Custom HTML tab
            body_text = self.body_text.get('1.0', tk.END).strip()
            
            # Start sending emails
            self.thread_safe_log_message("=== CONNECTING TO SMTP ===")
            
            sent_count = 0
            fail_count = 0
            
            try:
                # Create SMTP connection
                self.thread_safe_log_message(f"🔌 Creating SMTP connection to {smtp_server}:{smtp_port}")
                smtp_connection = smtplib.SMTP(smtp_server, smtp_port, timeout=30)
                self.thread_safe_log_message("✅ SMTP object created successfully")
                
                self.thread_safe_log_message("🔒 Starting TLS...")
                smtp_connection.starttls()
                self.thread_safe_log_message("✅ TLS started successfully")
                
                self.thread_safe_log_message("🔑 Logging in...")
                smtp_connection.login(smtp_username, smtp_password)
                self.thread_safe_log_message("✅ SMTP login successful!")
                
                self.thread_safe_log_message("=== STARTING EMAIL SENDING ===")
                
                # Now send all emails using the same connection
                for i, recipient in enumerate(recipients, 1):
                    if self.stop_event.is_set():
                        self.thread_safe_log_message("⛔ Sending stopped by user")
                        break
                    
                    # Check for pause
                    while self.pause_event.is_set():
                        time.sleep(0.5)  # Wait while paused
                        if self.stop_event.is_set():
                            self.thread_safe_log_message("⛔ Sending stopped while paused")
                            break
                    
                    if self.stop_event.is_set():
                        break
                    
                    try:
                        self.thread_safe_log_message(f"📧 Processing email {i}/{len(recipients)} to {recipient}")
                        
                        # Create message
                        msg = MIMEMultipart('alternative')
                        
                        # Replace tags in subject and from_name
                        personalized_subject = self.replace_tags(subject, recipient)
                        # Use from_name from individual SMTP config (not global)
                        personalized_from_name = self.replace_tags(config.get('from_name', 'AI Mailer Pro'), recipient)
                        
                        # Debug logging
                        self.thread_safe_log_message(f"🔍 Original subject: '{subject}'")
                        self.thread_safe_log_message(f"🔍 Personalized subject: '{personalized_subject}'")
                        self.thread_safe_log_message(f"🔍 From name: '{personalized_from_name}'")
                        
                        msg['From'] = f"{personalized_from_name} <{smtp_username}>"
                        msg['To'] = recipient.strip()
                        msg['Subject'] = personalized_subject
                        
                        # Replace tags in HTML and body text
                        personalized_html = self.replace_tags(html_content, recipient)
                        personalized_body_text = self.replace_tags(body_text, recipient) if body_text else ""
                        
                        # Handle different HTML types
                        self.thread_safe_log_message(f"🔍 HTML Type: {html_type}")
                        if html_type == "PDF Attachment":
                            # Use the reliable PDF converter
                            try:
                                from simple_pdf_converter import convert_html_to_pdf
                                
                                # Convert HTML to PDF
                                pdf_path = convert_html_to_pdf(personalized_html, personalized_subject, recipient)
                                
                                if pdf_path and os.path.exists(pdf_path):
                                    # Attach PDF to email
                                    with open(pdf_path, 'rb') as pdf_file:
                                        pdf_attachment = MIMEApplication(pdf_file.read(), _subtype="pdf")
                                        pdf_attachment.add_header('Content-Disposition', 'attachment', filename='email.pdf')
                                        pdf_attachment.add_header('Content-Type', 'application/pdf')
                                        msg.attach(pdf_attachment)
                                    
                                    # Clean up temporary PDF
                                    try:
                                        os.unlink(pdf_path)
                                    except:
                                        pass
                                    
                                    self.thread_safe_log_message(f"✅ PDF created and attached for {recipient}")
                                else:
                                    self.thread_safe_log_message(f"❌ Failed to create PDF for {recipient}", is_error=True)
                                    
                            except Exception as e:
                                self.thread_safe_log_message(f"❌ PDF generation failed: {str(e)}", is_error=True)
                                import traceback
                                self.thread_safe_log_message(f"📋 Error details: {traceback.format_exc()}", is_error=True)
                        
                        elif html_type == "Image Attachment":
                            # Use the improved image converter
                            try:
                                from simple_pdf_converter import convert_html_to_image
                                from email.mime.image import MIMEImage
                                
                                # Convert HTML to image
                                img_path = convert_html_to_image(personalized_html, personalized_subject, recipient)
                                
                                if img_path and os.path.exists(img_path):
                                    # Attach image to email
                                    with open(img_path, 'rb') as img_file:
                                        img_attachment = MIMEImage(img_file.read(), _subtype="png")
                                        img_attachment.add_header('Content-Disposition', 'attachment', filename='email.png')
                                        msg.attach(img_attachment)
                                    
                                    # Clean up temporary image
                                    try:
                                        os.unlink(img_path)
                                    except:
                                        pass
                                    
                                    self.thread_safe_log_message(f"✅ Image created and attached for {recipient}")
                                else:
                                    self.thread_safe_log_message(f"❌ Failed to create image for {recipient}", is_error=True)
                                    
                            except Exception as e:
                                self.thread_safe_log_message(f"❌ Image generation failed: {str(e)}", is_error=True)
                                import traceback
                                self.thread_safe_log_message(f"📋 Error details: {traceback.format_exc()}", is_error=True)
                        
                        else:  # Inline (default)
                            # Add body text if provided
                            if personalized_body_text and personalized_body_text.strip():
                                text_part = MIMEText(personalized_body_text, 'plain', 'utf-8')
                                msg.attach(text_part)
                            
                            # Attach HTML content
                            html_part = MIMEText(personalized_html, 'html', 'utf-8')
                            msg.attach(html_part)
                        
                        # Send email
                        smtp_connection.sendmail(smtp_username, recipient, msg.as_string())
                        sent_count += 1
                        
                        # Update SMTP count
                        config['sent_today'] = config.get('sent_today', 0) + 1
                        self.root.after(0, lambda: self.update_smtp_display(smtp_index))
                        
                        self.thread_safe_log_message(f"✅ [{i}/{len(recipients)}] Sent to {recipient}")
                        
                        # Delay between emails
                        time.sleep(1)
                        
                    except Exception as e:
                        fail_count += 1
                        self.thread_safe_log_message(f"❌ Failed to send to {recipient}: {str(e)}", is_error=True)
                        continue
                
                # Close connection
                smtp_connection.quit()
                self.thread_safe_log_message("✅ SMTP connection closed successfully")
                
                # Show results
                result_msg = f"SMTP {smtp_index + 1} email sending completed!\n\nTotal: {len(recipients)}\nSent: {sent_count}\nFailed: {fail_count}"
                self.thread_safe_show_info("Email Sending Complete", result_msg)
                self.thread_safe_log_message(f"🎉 SMTP {smtp_index + 1} completed! Sent: {sent_count}, Failed: {fail_count}")
                
            except Exception as e:
                self.thread_safe_show_error("SMTP Error", f"SMTP {smtp_index + 1} error: {str(e)}")
                self.thread_safe_log_message(f"❌ SMTP {smtp_index + 1} error: {str(e)}", is_error=True)
                
        except Exception as e:
            self.thread_safe_show_error("Error", f"Unexpected error in SMTP {smtp_index + 1}: {str(e)}")
            self.thread_safe_log_message(f"❌ Unexpected error in SMTP {smtp_index + 1}: {str(e)}", is_error=True)
    
    def save_smtp_configs(self):
        """Save SMTP configurations to file"""
        try:
            config_data = {
                'smtp_configs': self.smtp_configs,
                'rotation_enabled': self.smtp_rotation_enabled,
                'current_index': self.current_smtp_index
            }
            
            with open('smtp_configs.json', 'w', encoding='utf-8') as f:
                json.dump(config_data, f, indent=2, ensure_ascii=False)
            
            self.thread_safe_log_message("✅ SMTP configurations saved to smtp_configs.json")
        except Exception as e:
            self.thread_safe_log_message(f"❌ Failed to save configurations: {str(e)}", is_error=True)
    
    def load_smtp_configs(self):
        """Load SMTP configurations to file"""
        try:
            with open('smtp_configs.json', 'r', encoding='utf-8') as f:
                config_data = json.load(f)
            
            self.smtp_configs = config_data.get('smtp_configs', self.smtp_configs)
            self.smtp_rotation_enabled = config_data.get('rotation_enabled', True)
            self.current_smtp_index = config_data.get('current_index', 0)
            
            self.create_fixed_smtp_rows()
            self.log_message("SMTP configurations loaded successfully")
            self.thread_safe_log_message("✅ SMTP configurations loaded from smtp_configs.json")
        except FileNotFoundError:
            self.thread_safe_log_message("ℹ️ No saved configurations found. Current settings will be used.")
        except Exception as e:
            self.thread_safe_log_message(f"❌ Failed to load configurations: {str(e)}", is_error=True)
    
    def test_all_smtp(self):
        """Test all SMTP connections"""
        self.log_message("Testing all SMTP connections...")
        
        for i, config in enumerate(self.smtp_configs):
            if not config.get('enabled', True):
                continue
                
            try:
                # Test connection
                with smtplib.SMTP(config['server'], config['port'], timeout=10) as server:
                    server.starttls()
                    server.login(config['username'], config['password'])
                    self.log_message(f"✅ SMTP {i+1} ({config['username']}): Connection successful")
            except Exception as e:
                self.log_message(f"❌ SMTP {i+1} ({config['username']}): {str(e)}", is_error=True)
        
        self.log_message("SMTP testing completed")

    def sync_with_aws_panel(self):
        """Sync SMTP configurations with AWS panel"""
        if not self.aws_connected:
            messagebox.showwarning("Not Connected", "Please connect to AWS Panel first")
            return
        
        try:
            # Download SMTP configs from AWS panel
            aws_configs = self.aws_connection.get_smtp_configs()
            if aws_configs:
                self.smtp_configs = aws_configs
                self.create_fixed_smtp_rows()
                self.log_message("✅ SMTP configurations synced from AWS Panel")
                messagebox.showinfo("Sync Complete", "SMTP configurations updated from AWS Panel")
            else:
                messagebox.showerror("Sync Failed", "Could not retrieve configurations from AWS Panel")
        except Exception as e:
            messagebox.showerror("Sync Error", f"Error syncing with AWS Panel: {str(e)}")
    
    def upload_to_aws_panel(self):
        """Upload current SMTP configurations to AWS panel"""
        if not self.aws_connected:
            messagebox.showwarning("Not Connected", "Please connect to AWS Panel first")
            return
        
        try:
            # Upload current SMTP configs to AWS panel
            success = self.aws_connection.update_smtp_configs(self.smtp_configs)
            if success:
                self.log_message("✅ SMTP configurations uploaded to AWS Panel")
                messagebox.showinfo("Upload Complete", "SMTP configurations saved to AWS Panel")
            else:
                messagebox.showerror("Upload Failed", "Could not save configurations to AWS Panel")
        except Exception as e:
            messagebox.showerror("Upload Error", f"Error uploading to AWS Panel: {str(e)}")
    
    def setup_user_management_tab(self):
        """User Management tab for AWS Panel"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="USER INFO")
        
        # Main container
        main_frame = ttk.Frame(tab)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Title
        title_label = ttk.Label(main_frame, text="User Management", 
                               font=('Segoe UI', 16, 'bold'), foreground=self.accent_color)
        title_label.pack(pady=(0, 20))
        
        # Connection status
        if self.aws_connected:
            status_label = ttk.Label(main_frame, text="🔗 Connected to AWS Panel", 
                                   font=('Segoe UI', 12), foreground=self.success_color)
        else:
            status_label = ttk.Label(main_frame, text="🔴 Not connected to AWS Panel", 
                                   font=('Segoe UI', 12), foreground=self.error_color)
        status_label.pack(pady=(0, 20))
        
        # User list frame
        list_frame = ttk.LabelFrame(main_frame, text="Users", style='TButton')
        list_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Create Treeview for users
        columns = ('ID', 'Username', 'Email', 'Role', 'Status')
        self.user_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=10)
        
        # Configure columns
        for col in columns:
            self.user_tree.heading(col, text=col)
            self.user_tree.column(col, width=100)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.user_tree.yview)
        self.user_tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack tree and scrollbar
        self.user_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Buttons frame
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill='x', pady=(20, 0))
        
        # Action buttons
        refresh_btn = ttk.Button(button_frame, text="🔄 Refresh Users", 
                               command=self.refresh_users, style='TButton')
        refresh_btn.pack(side='left', padx=(0, 10))
        
        add_btn = ttk.Button(button_frame, text="➕ Add User", 
                           command=self.add_user_dialog, style='TButton')
        add_btn.pack(side='left', padx=(0, 10))
        
        edit_btn = ttk.Button(button_frame, text="✏️ Edit User", 
                            command=self.edit_user_dialog, style='TButton')
        edit_btn.pack(side='left', padx=(0, 10))
        
        delete_btn = ttk.Button(button_frame, text="🗑️ Delete User", 
                              command=self.delete_user_confirm, style='TButton')
        delete_btn.pack(side='left')
        
        # Load users if connected
        if self.aws_connected:
            self.refresh_users()
    
    def refresh_users(self):
        """Refresh user list from AWS panel"""
        if not self.aws_connected:
            messagebox.showwarning("Not Connected", "Please connect to AWS Panel first")
            return
        
        try:
            # Clear existing items
            for item in self.user_tree.get_children():
                self.user_tree.delete(item)
            
            # Get users from panel
            users = self.aws_connection.get_users()
            if users:
                for user in users:
                    self.user_tree.insert('', 'end', values=(
                        user.get('id', ''),
                        user.get('username', ''),
                        user.get('email', ''),
                        user.get('role', ''),
                        user.get('status', '')
                    ))
                self.log_message(f"✅ Loaded {len(users)} users from AWS Panel")
            else:
                self.log_message("No users found or connection failed")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load users: {str(e)}")
    
    def add_user_dialog(self):
        """Show dialog to add new user"""
        if not self.aws_connected:
            messagebox.showwarning("Not Connected", "Please connect to AWS Panel first")
            return
        
        # Create dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("Add New User")
        dialog.geometry("400x300")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Form fields
        ttk.Label(dialog, text="Username:").pack(pady=(20, 5))
        username_var = tk.StringVar()
        username_entry = ttk.Entry(dialog, textvariable=username_var, width=30)
        username_entry.pack(pady=(0, 10))
        
        ttk.Label(dialog, text="Email:").pack(pady=(5, 5))
        email_var = tk.StringVar()
        email_entry = ttk.Entry(dialog, textvariable=email_var, width=30)
        email_entry.pack(pady=(0, 10))
        
        ttk.Label(dialog, text="Password:").pack(pady=(5, 5))
        password_var = tk.StringVar()
        password_entry = ttk.Entry(dialog, textvariable=password_var, show='*', width=30)
        password_entry.pack(pady=(0, 10))
        
        ttk.Label(dialog, text="Role:").pack(pady=(5, 5))
        role_var = tk.StringVar(value="user")
        role_combo = ttk.Combobox(dialog, textvariable=role_var, values=["admin", "user", "viewer"], width=27)
        role_combo.pack(pady=(0, 20))
        
        def create_user():
            user_data = {
                'username': username_var.get(),
                'email': email_var.get(),
                'password': password_var.get(),
                'role': role_var.get()
            }
            
            success, message = self.aws_connection.create_user(user_data)
            if success:
                messagebox.showinfo("Success", message)
                dialog.destroy()
                self.refresh_users()
            else:
                messagebox.showerror("Error", message)
        
        # Buttons
        btn_frame = ttk.Frame(dialog)
        btn_frame.pack(fill='x', padx=20, pady=20)
        
        ttk.Button(btn_frame, text="Create", command=create_user).pack(side='right', padx=(10, 0))
        ttk.Button(btn_frame, text="Cancel", command=dialog.destroy).pack(side='right')
    
    def edit_user_dialog(self):
        """Show dialog to edit selected user"""
        selected = self.user_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a user to edit")
            return
        
        # Get selected user data
        user_id = self.user_tree.item(selected[0])['values'][0]
        # TODO: Implement edit user functionality
        messagebox.showinfo("Edit User", f"Edit user {user_id} - Coming soon!")
    
    def delete_user_confirm(self):
        """Confirm and delete selected user"""
        selected = self.user_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a user to delete")
            return
        
        user_id = self.user_tree.item(selected[0])['values'][0]
        username = self.user_tree.item(selected[0])['values'][1]
        
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete user '{username}'?"):
            success, message = self.aws_connection.delete_user(user_id)
            if success:
                messagebox.showinfo("Success", message)
                self.refresh_users()
            else:
                messagebox.showerror("Error", message)



    def setup_custom_html_tab(self):
        """Custom HTML input tab with template selection and CSV file selection"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="CUSTOM HTML")
        
        # Main container with compact spacing and scrolling
        main_container = ttk.Frame(tab)
        main_container.pack(fill='both', expand=True, padx=5, pady=3)
        
        # Create a canvas with scrollbar for better visibility
        canvas = tk.Canvas(main_container, bg='white', highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_container, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Bind mouse wheel to canvas for scrolling
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        # Top section: Template and File Selection
        top_section = ttk.LabelFrame(scrollable_frame, text="📋 Template & Recipients", style='TButton')
        top_section.pack(fill='x', pady=(0, 3))
        
        # Template selection
        template_frame = ttk.Frame(top_section)
        template_frame.pack(fill='x', padx=8, pady=3)
        
        ttk.Label(template_frame, text="🎯 SELECT TEMPLATE:", font=('Segoe UI', 10, 'bold'), foreground=self.accent_color).pack(anchor='w')
        
        self.custom_template_var = tk.StringVar()
        self.custom_template_combo = ttk.Combobox(
            template_frame,
            textvariable=self.custom_template_var,
            font=('Segoe UI', 10),
            style='TCombobox',
            height=15  # Show more items in dropdown
        )
        self.custom_template_combo.pack(fill='x', pady=(1, 3))
        
        # Load templates for custom tab
        self.load_templates_for_custom()
        
        # Add initial console messages
        self.log_message("Console initialized successfully")
        self.log_message("Ready to send emails")
        
        # Test tag replacement
        test_html = "Hello #NAME#, your payment of #PRICE# is due on #DATE#. Contact #TFN# for support."
        test_result = self.replace_tags(test_html, "test@example.com")
        self.log_message(f"Tag replacement test: {test_result}")
        

        
        # Bind template selection to auto-load HTML
        self.custom_template_combo.bind('<<ComboboxSelected>>', self.on_template_selected)
        
        # Email Content Section
        content_section = ttk.LabelFrame(scrollable_frame, text="✉️ Email Content", style='TButton')
        content_section.pack(fill='x', pady=(0, 3))
        
        content_grid = ttk.Frame(content_section)
        content_grid.pack(fill='x', padx=8, pady=3)
        
        # Send Button - Move to top of content section
        send_button_frame = ttk.Frame(content_grid)
        send_button_frame.pack(fill='x', pady=(0, 3))
        
        # Preview button (opens code+preview window)
        preview_btn = ttk.Button(
            send_button_frame,
            text="👁️ PREVIEW",
            command=self.open_preview_window,
            style='TButton'
        )
        preview_btn.pack(side='left', padx=(0, 10))
        
        # Main send button
        self.custom_send_button = tk.Button(
            send_button_frame,
            text="SEND EMAILS",
            command=self.send_custom_emails,
            font=('Segoe UI', 12, 'bold'),
            bg=self.success_color,
            fg='#ffffff',
            relief='raised',
            bd=3,
            padx=20,
            pady=5
        )
        self.custom_send_button.pack(anchor='center', pady=2)

        # Pause button
        self.custom_pause_button = tk.Button(
            send_button_frame,
            text="⏸️ PAUSE",
            command=self.pause_sending,
            font=('Segoe UI', 10, 'bold'),
            bg='#FFA500',
            fg='#FFFFFF',
            relief='raised',
            bd=2,
            padx=12,
            pady=3,
            state='disabled'  # Initially disabled
        )
        self.custom_pause_button.pack(side='right', padx=(10, 0))

        # Resume button
        self.custom_resume_button = tk.Button(
            send_button_frame,
            text="▶️ RESUME",
            command=self.resume_sending,
            font=('Segoe UI', 10, 'bold'),
            bg='#00AA00',
            fg='#FFFFFF',
            relief='raised',
            bd=2,
            padx=12,
            pady=3,
            state='disabled'  # Initially disabled
        )
        self.custom_resume_button.pack(side='right', padx=(10, 0))

        # Stop button
        self.custom_stop_button = tk.Button(
            send_button_frame,
            text="⛔ STOP",
            command=self.stop_sending,
            font=('Segoe UI', 10, 'bold'),
            bg=self.error_color,
            fg='#FFFFFF',
            relief='raised',
            bd=2,
            padx=12,
            pady=3
        )
        self.custom_stop_button.pack(side='right', padx=(10, 0))

        # Logout button (small, on the side)
        logout_button = tk.Button(
            send_button_frame,
            text="🚪 LOGOUT",
            command=self.logout,
            font=('Segoe UI', 9, 'bold'),
            bg='#FF4444',
            fg='#FFFFFF',
            relief='raised',
            bd=2,
            padx=10,
            pady=3
        )
        logout_button.pack(side='right', padx=(10, 0))
        

        
        # Body Text Row
        body_text_row = ttk.Frame(content_grid)
        body_text_row.pack(fill='x', pady=(0, 3))
        
        ttk.Label(body_text_row, text="📝 BODY TEXT:", font=('Segoe UI', 10, 'bold'), foreground=self.accent_color).pack(anchor='w')
        
        # Body text area
        self.body_text = scrolledtext.ScrolledText(
            body_text_row,
            height=3,  # 3 lines for body text
            font=('Segoe UI', 10),
            bg='#ffffff',  # White background
            fg='#000000',  # Black text
            insertbackground='#000000',  # Black cursor
            selectbackground=self.accent_color
        )
        self.body_text.pack(fill='both', expand=True, pady=(2, 0))
        
        # HTML Body Row
        body_row = ttk.Frame(content_grid)
        body_row.pack(fill='x', pady=(0, 3))
        
        ttk.Label(body_row, text="💻 HTML BODY:", font=('Segoe UI', 10, 'bold'), foreground=self.accent_color).pack(anchor='w')
        
        # HTML text area - reduced height to make space for HTML Type Selection
        self.html_text = scrolledtext.ScrolledText(
            body_row,
            height=6,  # Reduced height to 6 lines to make space
            font=('Segoe UI', 10),
            bg='#ffffff',  # White background
            fg='#000000',  # Black text
            insertbackground='#000000',  # Black cursor
            selectbackground=self.accent_color
        )
        self.html_text.pack(fill='both', expand=True, pady=(2, 0))
        
        # HTML Type Section - Move this BEFORE Email Configuration for better visibility
        html_type_section = ttk.LabelFrame(scrollable_frame, text="🎨 HTML Type Selection", style='TButton')
        html_type_section.pack(fill='x', pady=(3, 3))  # Compact padding
        
        # Email Configuration Section
        config_section = ttk.LabelFrame(scrollable_frame, text="⚙️ Email Configuration", style='TButton')
        config_section.pack(fill='x', pady=(0, 3))
        
        html_type_container = ttk.Frame(html_type_section)
        html_type_container.pack(fill='x', padx=10, pady=5)
        
        # Radio buttons for HTML type
        self.html_type_var = tk.StringVar(value="Inline (default)")

        inline_radio = tk.Radiobutton(
            html_type_container,
            text="📄 Inline",
            variable=self.html_type_var,
            value="Inline (default)",
            command=lambda: self.on_html_type_changed("Inline"),
            font=('Segoe UI', 12, 'bold'),
            bg=self.bg_color,
            fg=self.text_color,
            selectcolor=self.accent_color,
            activebackground=self.bg_color,
            activeforeground=self.accent_color,
            relief='raised',
            bd=3,
            padx=15,
            pady=8
        )
        inline_radio.pack(side='left', padx=(0, 15))

        pdf_radio = tk.Radiobutton(
            html_type_container,
            text="📎 PDF",
            variable=self.html_type_var,
            value="PDF Attachment",
            command=lambda: self.on_html_type_changed("PDF"),
            font=('Segoe UI', 12, 'bold'),
            bg=self.bg_color,
            fg=self.text_color,
            selectcolor=self.accent_color,
            activebackground=self.bg_color,
            activeforeground=self.accent_color,
            relief='raised',
            bd=3,
            padx=15,
            pady=8
        )
        pdf_radio.pack(side='left', padx=(0, 15))

        image_radio = tk.Radiobutton(
            html_type_container,
            text="🖼️ Image",
            variable=self.html_type_var,
            value="Image Attachment",
            command=lambda: self.on_html_type_changed("Image"),
            font=('Segoe UI', 12, 'bold'),
            bg=self.bg_color,
            fg=self.text_color,
            selectcolor=self.accent_color,
            activebackground=self.bg_color,
            activeforeground=self.accent_color,
            relief='raised',
            bd=3,
            padx=15,
            pady=8
        )
        image_radio.pack(side='left', padx=(0, 10))

        # Image format dropdown (next to Image)
        self.image_format_var = tk.StringVar(value="PNG")
        self.image_format_inline_label = ttk.Label(
            html_type_container,
            text="Format:",
            font=('Segoe UI', 10, 'bold'),
            foreground=self.accent_color,
        )
        self.image_format_inline_label.pack(side='left', padx=(0, 5))
        self.image_format_combo = ttk.Combobox(
            html_type_container,
            textvariable=self.image_format_var,
            values=["PNG", "JPEG"],
            width=8,
            state='readonly',
            style='TCombobox',
            font=('Segoe UI', 10)
        )
        self.image_format_combo.pack(side='left', padx=(0, 15))

        # Initialize image format control state
        self.on_html_type_changed("Inline")
        
        # Test button to verify HTML Type selection
        test_html_type_button = ttk.Button(
            html_type_container, 
            text="🧪 Test Selection", 
            command=lambda: self.log_message(f"🔍 Current HTML Type: '{self.html_type_var.get()}'")
        )
        test_html_type_button.pack(side='left', padx=(10, 0))
        
        # Debug button to show all HTML type options
        debug_html_type_button = ttk.Button(
            html_type_container, 
            text="🔍 Debug HTML Type", 
            command=lambda: self.log_message(f"🔍 HTML Type Variable: '{self.html_type_var.get()}' | Custom HTML Var: '{self.custom_html_as_var.get() if hasattr(self, 'custom_html_as_var') else 'Not set'}'")
        )
        debug_html_type_button.pack(side='left', padx=(10, 0))
        
        # Tags button for help
        tags_button = ttk.Button(
            html_type_container, 
            text="🏷️ TAGS", 
            command=self.show_tags_help
        )
        tags_button.pack(side='left', padx=(10, 0))
        
        # Store reference for later use
        self.custom_html_as_var = self.html_type_var
        
        # Configuration grid
        config_grid = ttk.Frame(config_section)
        config_grid.pack(fill='x', padx=10, pady=3)
        
        # Row 1: From Name and TFN
        row1 = ttk.Frame(config_grid)
        row1.pack(fill='x', pady=(0, 3))
        
        # From Name (removed - will use individual SMTP from_name)
        # ttk.Label(row1, text="👤 From Name:", font=('Segoe UI', 10, 'bold'), foreground=self.highlight_color).pack(side='left')
        # self.custom_from_name_var = tk.StringVar()
        # self.custom_from_name_var.set("AT Mailer Pro")
        # ttk.Entry(row1, textvariable=self.custom_from_name_var, font=('Segoe UI', 10), width=20).pack(side='left', padx=(5, 20))
        
        # TFN
        ttk.Label(row1, text="📞 TFN:", font=('Segoe UI', 10, 'bold'), foreground=self.highlight_color).pack(side='left')
        self.custom_tfn_var = tk.StringVar()
        self.custom_tfn_var.set("1 (800) 000-0000")
        ttk.Entry(row1, textvariable=self.custom_tfn_var, font=('Segoe UI', 10), width=20).pack(side='left', padx=(5, 20))
        
        # Row 2: Delay and HTML Processing
        row2 = ttk.Frame(config_grid)
        row2.pack(fill='x', pady=(0, 3))
        
        # Delay
        ttk.Label(row2, text="⏱️ Delay (sec):", font=('Segoe UI', 10, 'bold'), foreground=self.highlight_color).pack(side='left')
        self.custom_manual_delay = tk.IntVar(value=1)
        ttk.Scale(row2, from_=0, to=10, orient='horizontal', variable=self.custom_manual_delay, length=120).pack(side='left', padx=(5, 10))
        ttk.Label(row2, textvariable=self.custom_manual_delay, font=('Segoe UI', 10)).pack(side='left', padx=(0, 20))
        

        
        # Row 3: HTML Type and Attachments
        row3 = ttk.Frame(config_grid)
        row3.pack(fill='x', pady=(0, 1))  # Reduced padding
        
        # Attachments
        ttk.Label(row3, text="Attachments:", font=('Courier', 9), foreground=self.highlight_color).pack(side='left')
        ttk.Button(row3, text="Add Attachment", command=self.add_custom_attachment, style='TButton').pack(side='left', padx=(5, 0))
        
        # Attachments list frame
        self.custom_attachment_frame = ttk.Frame(config_grid)
        self.custom_attachment_frame.pack(fill='x', pady=(1, 0))  # Reduced padding
        
        self.custom_attachment_list = []
        self.custom_attachment_vars = []

    def load_templates_for_custom(self):
        """Load available templates for the custom HTML tab"""
        try:
            templates = []
            # Try multiple possible template locations for both development and executable
            template_paths = [
                "templates",  # Current directory
                os.path.join(os.path.dirname(__file__), "templates"),  # Script directory
                os.path.join(os.getcwd(), "templates"),  # Working directory
                os.path.join(os.path.dirname(sys.executable), "templates"),  # Executable directory
                os.path.join(os.path.dirname(sys.executable), "..", "templates"),  # Parent of executable
                os.path.join(os.path.dirname(sys.executable), "..", "..", "templates"),  # Grandparent of executable
            ]
            
            for template_path in template_paths:
                if os.path.exists(template_path):
                    try:
                        for f in os.listdir(template_path):
                            if f.endswith(".py") and not f.startswith('_'):
                                templates.append(f[:-3])
                        if templates:  # If we found templates, break
                            break
                    except Exception as e:
                        self.log_message(f"⚠️ Error reading {template_path}: {e}")
                        continue
            
            self.custom_template_combo['values'] = templates
            if templates:
                self.custom_template_combo.current(0)
                self.log_message(f"Templates loaded for custom HTML tab from {template_path}: {len(templates)} templates found")
                # Debug: Show first few template names
                template_names = templates[:5]  # Show first 5
                self.log_message(f"Available templates: {', '.join(template_names)}{'...' if len(templates) > 5 else ''}")
            else:
                self.log_message("No templates found for custom HTML tab", is_error=True)
        except Exception as e:
            self.log_message(f"Error loading templates for custom HTML tab: {str(e)}", is_error=True)

    def show_html_type_menu(self, parent, options):
        """Show a popup menu for HTML type selection"""
        try:
            # Create popup menu
            popup = tk.Menu(parent, tearoff=0, bg='#181c24', fg=self.text_color, activebackground='#23263a', activeforeground=self.highlight_color)
            
            # Add options to popup menu
            for option in options:
                popup.add_command(
                    label=option,
                    command=lambda opt=option: self.select_html_type(opt)
                )
            
            # Show popup menu at button position
            x = parent.winfo_rootx() + self.html_type_button.winfo_x()
            y = parent.winfo_rooty() + self.html_type_button.winfo_y() + self.html_type_button.winfo_height()
            popup.post(x, y)
            
            self.log_message("HTML Type popup menu opened")
        except Exception as e:
            self.log_message(f"Error showing HTML type menu: {str(e)}", is_error=True)

    def select_html_type(self, option):
        """Handle HTML type selection from popup menu"""
        try:
            self.custom_html_as_var.set(option)
            self.html_type_button.config(text=option)
            self.log_message(f"HTML Type changed to: {option}")
        except Exception as e:
            self.log_message(f"Error selecting HTML type: {str(e)}", is_error=True)

    def show_tags_help(self):
        """Show tags help window"""
        try:
            # Create help window
            help_window = tk.Toplevel(self.root)
            help_window.title("🏷️ Available Tags")
            help_window.geometry("600x500")
            help_window.configure(bg='#181c24')
            
            # Make window modal
            help_window.transient(self.root)
            help_window.grab_set()
            
            # Title
            title_label = tk.Label(
                help_window,
                text="🏷️ Available Tags in AI Mailer Pro",
                font=('Segoe UI', 16, 'bold'),
                bg='#181c24',
                fg='#00ff88'
            )
            title_label.pack(pady=(20, 10))
            
            # Create scrollable text area
            text_frame = tk.Frame(help_window, bg='#181c24')
            text_frame.pack(fill='both', expand=True, padx=20, pady=10)
            
            text_widget = scrolledtext.ScrolledText(
                text_frame,
                wrap=tk.WORD,
                font=('Consolas', 11),
                bg='#23263a',
                fg='#ffffff',
                insertbackground='#ffffff',
                selectbackground='#00ff88',
                selectforeground='#000000'
            )
            text_widget.pack(fill='both', expand=True)
            
            # Tags information
            tags_info = """
🏷️ AVAILABLE TAGS IN AI MAILER PRO
=====================================

📧 EMAIL TAGS:
{email}          - Recipient's email address
{name}           - Recipient's name (from email or CSV)
{first_name}     - First name only
{last_name}      - Last name only
{domain}         - Email domain (e.g., gmail.com)

📅 DATE & TIME TAGS:
{date}           - Current date (DD-MM-YYYY)
{time}           - Current time (HH:MM:SS)
{day}            - Day of week (Monday, Tuesday, etc.)
{month}          - Month name (January, February, etc.)
{year}           - Current year (2025)

🔢 RANDOM TAGS:
{random_number}  - Random number (1-1000)
{random_name}    - Random name from list
{random_company} - Random company name
{random_phone}   - Random phone number

📊 CSV COLUMN TAGS:
{column_1}       - First column from CSV
{column_2}       - Second column from CSV
{column_3}       - Third column from CSV
...and so on

🎯 USAGE EXAMPLES:
==================

Subject: "Hello {name}, your invoice is ready"
Body: "Dear {first_name}, your order for ${amount} has been processed on {date}."

From Name: "{company_name} Support"
Subject: "Your account {account_id} has been updated"

📝 NOTES:
- Tags are case-sensitive
- Use {tag_name} format exactly
- Tags work in Subject, Body, From Name, and HTML content
- If tag value is not found, it will be replaced with empty string
- CSV columns are automatically detected and available as tags

🔧 ADVANCED TAGS:
{timestamp}      - Unix timestamp
{email_prefix}   - Email part before @
{email_suffix}   - Email part after @
{random_color}   - Random color name
{random_city}    - Random city name
{random_country} - Random country name

💡 TIP: You can combine multiple tags in one field!
Example: "Hello {first_name} from {company}, your order #{order_id} is ready!"
            """
            
            text_widget.insert('1.0', tags_info)
            text_widget.config(state='disabled')  # Make read-only
            
            # Close button
            close_button = tk.Button(
                help_window,
                text="✅ Close",
                command=help_window.destroy,
                font=('Segoe UI', 12, 'bold'),
                bg='#00ff88',
                fg='#000000',
                relief='raised',
                bd=2,
                padx=20,
                pady=5
            )
            close_button.pack(pady=(10, 20))
            
        except Exception as e:
            self.log_message(f"Error showing tags help: {str(e)}", is_error=True)

    def on_html_type_changed(self, human_label):
        """Enable/disable image format controls when HTML type changes"""
        try:
            self.log_message(f"HTML Type: {human_label} selected")
            is_image = (self.html_type_var.get() == "Image Attachment")
            # Enable the inline dropdown when Image is selected; disable otherwise
            try:
                if hasattr(self, 'image_format_combo'):
                    self.image_format_combo.config(state='readonly' if is_image else 'disabled')
                if hasattr(self, 'image_format_inline_label'):
                    fg = self.accent_color if is_image else '#4b4f5e'
                    self.image_format_inline_label.config(foreground=fg)
            except Exception:
                pass
        except Exception as e:
            self.log_message(f"Error handling HTML type change: {str(e)}", is_error=True)

    def logout(self):
        """Logout function"""
        try:
            result = messagebox.askyesno("Logout", "Are you sure you want to logout?\n\nThis will close the application.")
            if result:
                self.log_message("Logging out...")
                # Clear sensitive data
                if hasattr(self, 'smtp_password'):
                    self.smtp_password.set('')
                if hasattr(self, 'smtp_username'):
                    self.smtp_username.set('')
                    
                # Clear session data
                self.aws_connected = False
                self.aws_user_data = None
                
                self.log_message("Logged out successfully. Credentials cleared.")
                
                # Force close all windows
                try:
                    self.root.destroy()
                except:
                    pass
                
                # Force exit
                os._exit(0)
        except Exception as e:
            self.log_message(f"Error during logout: {str(e)}", is_error=True)

    def on_template_selected(self, event):
        """Automatically load HTML content from the selected template into the custom HTML tab"""
        selected_template = self.custom_template_var.get()
        if not selected_template:
            self.log_message("No template selected for custom HTML tab.", is_error=True)
            return
        
        try:
            # Try multiple possible template locations
            template_paths = [
                f"templates/{selected_template}.py",
                f"New folder/templates/{selected_template}.py",
                f"New folder\\templates\\{selected_template}.py",
                f"{selected_template}.py"
            ]
            
            template_path = None
            for path in template_paths:
                if os.path.exists(path):
                    template_path = path
                    break
            
            if not template_path:
                    self.log_message(f"Template file not found: {selected_template}.py", is_error=True)
                    return

            with open(template_path, 'r', encoding='utf-8') as f:
                template_content = f.read()
            
            # Look for HTML content in the template
            html_content = self.extract_html_from_template(template_content, selected_template)
            
            if html_content:
                # Clear existing content and insert template HTML         
                self.html_text.delete('1.0', tk.END)
                self.html_text.insert('1.0', html_content)
                
                self.log_message(f"HTML content from {selected_template} loaded into custom HTML tab.")
            else:
                self.log_message(f"Could not extract HTML content from {selected_template}", is_error=True)
                
        except Exception as e:
            self.log_message(f"Failed to load template HTML for custom tab: {str(e)}", is_error=True)



    def extract_html_from_template(self, template_content, template_name):
        """Extract HTML content from template file"""
        try:
            # First try to find HTML content directly in the file
            html_patterns = [
                r'<html[^>]*>.*?</html>',
                r'<body[^>]*>.*?</body>',
                r'<div[^>]*>.*?</div>',
                r'<table[^>]*>.*?</table>'
            ]
            
            for pattern in html_patterns:
                matches = re.findall(pattern, template_content, re.DOTALL | re.IGNORECASE)
                if matches:
                    # Return the longest match (most complete HTML)
                    longest_match = max(matches, key=len)
                    self.thread_safe_log_message(f"✅ Found HTML content in {template_name} using pattern")
                    return longest_match
            
            # If no HTML found, try to call create_email_body function
            if 'def create_email_body' in template_content:
                try:
                    import importlib.util
                    
                    # Try multiple possible template locations
                    template_paths = [
                        f"templates/{template_name}.py",
                        f"New folder/templates/{template_name}.py",
                        f"New folder\\templates\\{template_name}.py",
                        f"{template_name}.py"
                    ]
                    
                    template_path = None
                    for path in template_paths:
                        if os.path.exists(path):
                            template_path = path
                            break
                    
                    if template_path:
                        spec = importlib.util.spec_from_file_location(template_name, template_path)
                        module = importlib.util.module_from_spec(spec)
                        spec.loader.exec_module(module)
                        
                        # Call create_email_body with sample data
                        sample_email = "test@example.com"
                        sample_smtp = {
                            'server': 'smtp.gmail.com',
                            'port': 587,
                            'sender': 'test@gmail.com',
                            'password': 'password',
                            'tfn': '1 (800) 000-0000'
                        }
                        
                        html_content = module.create_email_body(sample_email, sample_smtp)
                        self.thread_safe_log_message(f"✅ Generated HTML content from {template_name} using create_email_body")
                        return html_content
                except Exception as e:
                    self.thread_safe_log_message(f"⚠️ Could not call create_email_body: {str(e)}")
            
            # If still no HTML found, look for HTML strings in quotes
            html_quotes = re.findall(r'"""(.*?)"""', template_content, re.DOTALL)
            if html_quotes:
                for quote in html_quotes:
                    if '<html' in quote or '<body' in quote or '<div' in quote:
                        self.thread_safe_log_message(f"✅ Found HTML content in {template_name} from triple quotes")
                        return quote
            
            # Look for HTML in return statements
            return_patterns = [
                r'return f"""(.*?)"""',
                r'return """(.*?)"""',
                r'return f"(.*?)"',
                r'return "(.*?)"'
            ]
            
            for pattern in return_patterns:
                matches = re.findall(pattern, template_content, re.DOTALL)
                for match in matches:
                    if '<html' in match or '<body' in match or '<div' in match:
                        self.thread_safe_log_message(f"✅ Found HTML content in {template_name} from return statement")
                        return match
            
            # Last resort: look for any HTML-like content
            lines = template_content.split('\n')
            html_lines = []
            in_html = False
            
            for line in lines:
                if '<html' in line or '<body' in line or '<div' in line or '<table' in line:
                    in_html = True
                if in_html:
                    html_lines.append(line)
                if '</html>' in line or '</body>' in line:
                    break
            
            if html_lines:
                html_content = '\n'.join(html_lines)
                self.thread_safe_log_message(f"✅ Found HTML content in {template_name} from line scanning")
                return html_content
            
            self.thread_safe_log_message(f"❌ No HTML content found in {template_name}")
            return None
                
        except Exception as e:
            self.thread_safe_log_message(f"❌ Error extracting HTML from {template_name}: {str(e)}", is_error=True)
            return None

    def add_custom_attachment(self):
        """Add attachment for custom HTML tab"""
        file_path = filedialog.askopenfilename(title="Select Attachment")
        if file_path:
            risky_exts = ['.exe', '.js', '.bat', '.cmd', '.vbs', '.scr', '.pif', '.com', '.cpl']
            ext = os.path.splitext(file_path)[1].lower()
            size_mb = os.path.getsize(file_path) / (1024*1024)
            
            if ext in risky_exts:
                messagebox.showwarning("Risky Attachment", f"Warning: {ext} files are risky and may be blocked by email providers.")
            if size_mb > 5:
                messagebox.showwarning("Large Attachment", f"Warning: This file is {size_mb:.1f} MB. Large attachments may be blocked or slow to send.")
            
            attach_type_var = tk.StringVar()
            attach_type_var.set("PDF Attachment")
            
            row = ttk.Frame(self.custom_attachment_frame)
            row.pack(fill='x', pady=1)
            
            # File name
            ttk.Label(row, text=os.path.basename(file_path), font=('Courier', 8), width=30).pack(side='left')
            
            # Type combo
            type_combo = ttk.Combobox(row, textvariable=attach_type_var, values=["Inline Image", "PDF Attachment", "Image Attachment", "Other"], width=15)
            type_combo.pack(side='left', padx=5)
            
            # Remove button
            def remove():
                row.destroy()
                for i, (p, v, r) in enumerate(self.custom_attachment_vars):
                    if r == row:
                        self.custom_attachment_vars.pop(i)
                        self.custom_attachment_list.pop(i)
                        break
            
            ttk.Button(row, text="Remove", command=remove, style='TButton').pack(side='left', padx=5)
            
            self.custom_attachment_list.append({'path': file_path, 'type': attach_type_var})
            self.custom_attachment_vars.append((file_path, attach_type_var, row))

    def send_custom_emails(self):
        """Send custom HTML emails"""
        if self.is_sending:
            self.log_message("Another send is already in progress", is_error=True)
            return
        self.is_sending = True
        self.stop_event.clear()
        self.pause_event.clear()
        # Disable send buttons while sending
        try:
            if hasattr(self, 'custom_send_button'):
                self.custom_send_button.config(state='disabled')
            if hasattr(self, 'custom_pause_button'):
                self.custom_pause_button.config(state='normal')
            if hasattr(self, 'custom_resume_button'):
                self.custom_resume_button.config(state='disabled')
            if hasattr(self, 'template_send_button'):
                self.template_send_button.config(state='disabled')
        except Exception:
            pass
        self.log_message("Starting custom email sending process...")
        self.thread_safe_update_status("Preparing to send custom emails...")
        
        # Start email sending in a separate thread
        thread = threading.Thread(target=self._send_custom_emails_thread)
        thread.daemon = True
        thread.start()

    def _send_custom_emails_thread(self):
        """Send custom emails in a separate thread"""
        try:
            self.thread_safe_log_message("=== STARTING EMAIL SENDING PROCESS ===")
            
            # Get SMTP settings from rotation system FIRST
            smtp_config, smtp_index = self.get_next_available_smtp()
            if not smtp_config:
                self.thread_safe_show_error("Error", "No available SMTP configurations! Check daily limits and enable status.")
                self.thread_safe_log_message("❌ No available SMTP configurations", is_error=True)
                return
            
            # Load recipients from SMTP config
            recipients = []
            if smtp_config.get('recipient_file'):
                try:
                    recipient_file = smtp_config['recipient_file']
                    if recipient_file.endswith('.csv'):
                        import pandas as pd
                        df = pd.read_csv(recipient_file)
                        if len(df.columns) == 1:
                            recipients = df.iloc[:, 0].tolist()  # Single column
                        else:
                            recipients = df.iloc[:, 0].tolist()  # First column
                    else:  # .txt file
                        with open(recipient_file, 'r') as f:
                            recipients = [line.strip() for line in f if line.strip()]
                    
                    self.thread_safe_log_message(f"✅ Loaded {len(recipients)} recipients from {recipient_file}")
                except Exception as e:
                    self.thread_safe_show_error("Error", f"Failed to read recipient file: {str(e)}")
                    self.thread_safe_log_message(f"Failed to read recipient file: {str(e)}", is_error=True)
                    return
            else:
                self.thread_safe_show_error("Error", "No recipient file configured for this SMTP!")
                self.thread_safe_log_message("❌ No recipient file configured", is_error=True)
                return
            
            smtp_username = smtp_config['username'].strip()
            smtp_password = smtp_config['password'].strip()
            smtp_server = smtp_config['server'].strip()
            smtp_port = int(smtp_config['port'])
            subject = smtp_config.get('subject', 'Email from AI Mailer Pro')
            
            self.thread_safe_log_message("=== SMTP SETTINGS ===")
            self.thread_safe_log_message(f"Server: {smtp_server}")
            self.thread_safe_log_message(f"Port: {smtp_port}")
            self.thread_safe_log_message(f"Username: {smtp_username}")
            self.thread_safe_log_message(f"Subject: {subject}")
            self.thread_safe_log_message(f"Daily Limit: {smtp_config.get('sent_today', 0)}/{smtp_config.get('daily_limit', 500)}")
            
            if not all([smtp_username, smtp_password, smtp_server, smtp_port]):
                self.thread_safe_show_error("Error", "Please configure SMTP settings first!")
                self.thread_safe_log_message("❌ SMTP settings not configured", is_error=True)
                return
            
            # Validate email format
            if '@' not in smtp_username or '.' not in smtp_username:
                self.thread_safe_show_error("Error", "Please enter a valid email address!")
                self.thread_safe_log_message("❌ Invalid email format", is_error=True)
                return
            
            self.thread_safe_log_message("✅ SMTP settings loaded successfully")
            
            # Get email content
            body_text = self.body_text.get('1.0', tk.END).strip()
            html_content = self.html_text.get('1.0', tk.END).strip()
            
            if not html_content:
                self.thread_safe_show_error("Error", "Please enter HTML content!")
                self.thread_safe_log_message("❌ HTML content missing", is_error=True)
                return
            
            self.thread_safe_log_message("✅ Email content loaded successfully")
            
            # Get HTML type selection
            html_type = self.custom_html_as_var.get()
            self.thread_safe_log_message(f"HTML Type: {html_type}")
            
            # Get delay
            delay = self.custom_manual_delay.get()
            self.thread_safe_log_message(f"Delay: {delay} seconds")
            
            # Start sending emails
            self.thread_safe_log_message("=== CONNECTING TO SMTP ===")
            self.thread_safe_update_status("Connecting to SMTP server...")
            
            sent_count = 0
            fail_count = 0
            
            # Create a single SMTP connection for all emails
            try:
                self.thread_safe_log_message(f"🔌 Creating SMTP connection to {smtp_server}:{smtp_port}")
                smtp_connection = smtplib.SMTP(smtp_server, smtp_port, timeout=30)
                self.thread_safe_log_message("✅ SMTP object created successfully")
                
                self.thread_safe_log_message("🔒 Starting TLS...")
                smtp_connection.starttls()
                self.thread_safe_log_message("✅ TLS started successfully")
                
                self.thread_safe_log_message("🔑 Logging in...")
                smtp_connection.login(smtp_username, smtp_password)
                self.thread_safe_log_message("✅ SMTP login successful!")
                self.thread_safe_update_status("SMTP connected successfully")
                
                self.thread_safe_log_message("=== STARTING EMAIL SENDING ===")
                
                # Now send all emails using the same connection
                for i, recipient in enumerate(recipients, 1):
                    if self.stop_event.is_set():
                        self.thread_safe_log_message("⛔ Sending stopped by user")
                        break
                    
                    # Check for pause
                    while self.pause_event.is_set():
                        time.sleep(0.5)  # Wait while paused
                        if self.stop_event.is_set():
                            self.thread_safe_log_message("⛔ Sending stopped while paused")
                            break
                    
                    if self.stop_event.is_set():
                        break
                    
                    try:
                        self.thread_safe_log_message(f"📧 Processing email {i}/{len(recipients)} to {recipient}")
                        
                        # Create message
                        msg = MIMEMultipart('alternative')
                        
                        # Get sender name from custom field or SMTP config and replace tags
                        custom_from_name = ""
                        if hasattr(self, 'custom_from_name_var'):
                            custom_from_name = self.custom_from_name_var.get().strip()
                        
                        smtp_from_name = smtp_config.get('from_name', 'AT Mailer Pro').strip()
                        
                        if custom_from_name:
                            sender_name = custom_from_name
                            self.thread_safe_log_message(f"🔍 Using custom from name: '{custom_from_name}'")
                        else:
                            sender_name = smtp_from_name
                            self.thread_safe_log_message(f"🔍 Using SMTP from name: '{smtp_from_name}'")
                        
                        # Replace tags in sender name
                        self.thread_safe_log_message(f"🔍 Original sender name: '{sender_name}'")
                        personalized_sender_name = self.replace_tags(sender_name, recipient)
                        self.thread_safe_log_message(f"🔍 Personalized sender name: '{personalized_sender_name}'")
                        
                        msg['From'] = f"{personalized_sender_name} <{smtp_username.strip()}>"
                        msg['To'] = recipient.strip()  # Remove any whitespace/newlines
                        
                        # Replace tags in subject
                        personalized_subject = self.replace_tags(subject, recipient)
                        
                        # Check if user wants to send as HTML or raw code
                        # Process HTML content - always send as formatted HTML output
                        personalized_html = self.replace_tags(html_content, recipient)
                        self.thread_safe_log_message(f"📄 Processing as HTML (formatted output)")
                        
                        # Clean and encode HTML content to handle Unicode characters
                        try:
                            # Remove or replace problematic Unicode characters
                            personalized_html = personalized_html.encode('ascii', 'ignore').decode('ascii')
                            personalized_subject = personalized_subject.encode('ascii', 'ignore').decode('ascii')
                        except Exception as e:
                            self.thread_safe_log_message(f"Character encoding issue: {str(e)}", is_error=True)
                            # Fallback: use basic ASCII
                            personalized_html = self.replace_tags(html_content, recipient).encode('ascii', 'ignore').decode('ascii')
                            personalized_subject = subject.encode('ascii', 'ignore').decode('ascii')
                        
                        # Set the personalized subject in the message
                        msg['Subject'] = personalized_subject.strip()
                        
                        self.thread_safe_log_message(f"Subject: {personalized_subject}")
                        
                        # Process body text
                        if body_text:
                            personalized_body_text = self.replace_tags(body_text, recipient)
                            self.thread_safe_log_message(f"Body Text: {personalized_body_text[:50]}...")
                        else:
                            personalized_body_text = ""
                        
                        # Validate email headers
                        if not self.validate_email_headers(msg):
                            self.thread_safe_log_message(f"❌ Email headers validation failed for {recipient}", is_error=True)
                            continue
                        
                        # Handle different HTML types
                        self.thread_safe_log_message(f"Processing HTML type: {html_type}")
                        
                        # Import required modules for attachments
   # ...existing code...
                        try:
                            from email.mime.application import MIMEApplication
                            from email.mime.image import MIMEImage
                        except ImportError as e:
                            self.thread_safe_log_message(f"❌ Failed to import MIME modules: {str(e)}", is_error=True)
                        
                        # Check if required libraries are available
                        PDFKIT_AVAILABLE = False
                        IMGKIT_AVAILABLE = False
                        PIL_AVAILABLE = False
                        
                        try:
                            import pdfkit
                            PDFKIT_AVAILABLE = True
                        except ImportError:
                            pass
                        
                        try:
                            import imgkit
                            IMGKIT_AVAILABLE = True
                        except ImportError:
                            pass
                        
                        try:
                            from PIL import Image, ImageDraw
                            PIL_AVAILABLE = True
                        except ImportError:
                            pass
                        
                        if html_type == "Image Attachment":
                            import tempfile, os, re
                            if IMGKIT_AVAILABLE:
                                try:
                                    # prefer WeasyPrint if available (imgkit alternative not always reliable)
                                    try:
                                        from weasyprint import HTML
                                        complete_html = f"""<html><body>{personalized_html}</body></html>"""
                                        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp_img:
                                            HTML(string=complete_html).write_png(tmp_img.name)
                                        with open(tmp_img.name, 'rb') as img_file:
                                            img_attachment = MIMEImage(img_file.read(), _subtype="png")
                                            img_attachment.add_header('Content-Disposition', 'attachment', filename='email.png')
                                            msg.attach(img_attachment)
                                        os.unlink(tmp_img.name)
                                        self.thread_safe_log_message(f"✅ Image created via WeasyPrint for {recipient}")
                                    except Exception:
                                        # fallback to imgkit if configured
                                        import imgkit
                                        complete_html = f"<html><body>{personalized_html}</body></html>"
                                        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp_img:
                                            imgkit.from_string(complete_html, tmp_img.name)
                                        with open(tmp_img.name, 'rb') as img_file:
                                            img_attachment = MIMEImage(img_file.read(), _subtype="png")
                                            img_attachment.add_header('Content-Disposition', 'attachment', filename='email.png')
                                            msg.attach(img_attachment)
                                        os.unlink(tmp_img.name)
                                        self.thread_safe_log_message(f"✅ Image created via imgkit for {recipient}")
                                except Exception as e:
                                    self.thread_safe_log_message(f"Image generation failed ({str(e)}). Using Pillow fallback.", is_error=True)
                                    # Pillow fallback
                                    try:
                                        from PIL import Image, ImageDraw, ImageFont
                                        clean_html = re.sub(r'<br/?>', '\n', personalized_html)
                                        clean_html = re.sub(r'<[^>]+>', '', clean_html).strip()
                                        img = Image.new('RGB', (1200, 800), color='white')
                                        draw = ImageDraw.Draw(img)
                                        try:
                                            font = ImageFont.truetype("arial.ttf", 16)
                                        except Exception:
                                            from PIL import ImageFont
                                            font = ImageFont.load_default()
                                        y = 30
                                        draw.text((50, y), "Email Content", fill='#2c3e50', font=font); y += 40
                                        draw.text((50, y), f"Subject: {personalized_subject[:120]}", fill='#333', font=font); y += 30
                                        draw.text((50, y), f"To: {recipient[:120]}", fill='#333', font=font); y += 40
                                        for line in clean_html.split('\n')[:30]:
                                            draw.text((50, y), line[:120], fill='#333', font=font)
                                            y += 20
                                            if y > 750:
                                                break
                                        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp_img:
                                            img.save(tmp_img.name, format='PNG')
                                        with open(tmp_img.name, 'rb') as img_file:
                                            img_attachment = MIMEImage(img_file.read(), _subtype="png")
                                            img_attachment.add_header('Content-Disposition', 'attachment', filename='email.png')
                                            msg.attach(img_attachment)
                                        os.unlink(tmp_img.name)
                                        self.thread_safe_log_message(f"✅ Image created via Pillow for {recipient}")
                                    except Exception as e2:
                                        self.thread_safe_log_message(f"❌ Image creation failed: {str(e2)}", is_error=True)
                            else:
                                # No image conversion libs available -> use Pillow only
                                try:
                                    from PIL import Image, ImageDraw, ImageFont
                                    clean_html = re.sub(r'<br/?>', '\n', personalized_html)
                                    clean_html = re.sub(r'<[^>]+>', '', clean_html).strip()
                                    img = Image.new('RGB', (1200, 800), color='white')
                                    draw = ImageDraw.Draw(img)
                                    try:
                                        font = ImageFont.truetype("arial.ttf", 16)
                                    except Exception:
                                        font = ImageFont.load_default()
                                    y = 30
                                    draw.text((50, y), "Email Content", fill='#2c3e50', font=font); y += 40
                                    for line in clean_html.split('\n')[:30]:
                                        draw.text((50, y), line[:120], fill='#333', font=font)
                                        y += 20
                                        if y > 750:
                                            break
                                    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp_img:
                                        img.save(tmp_img.name, format='PNG')
                                    with open(tmp_img.name, 'rb') as img_file:
                                        img_attachment = MIMEImage(img_file.read(), _subtype="png")
                                        img_attachment.add_header('Content-Disposition', 'attachment', filename='email.png')
                                        msg.attach(img_attachment)
                                    os.unlink(tmp_img.name)
                                    self.thread_safe_log_message(f"✅ Image created via Pillow for {recipient}")
                                except Exception as e:
                                    self.thread_safe_log_message(f"❌ Image creation failed: {str(e)}", is_error=True)
                        
                        # Add HTML content to message
                        html_part = MIMEText(personalized_html, 'html', 'utf-8')
                        msg.attach(html_part)
                        
                        # Add body text if provided
                        if personalized_body_text:
                            text_part = MIMEText(personalized_body_text, 'plain', 'utf-8')
                            msg.attach(text_part)
                        
                        # Send email
                        smtp_connection.sendmail(smtp_username, recipient, msg.as_string())
                        sent_count += 1
                        
                        # Update SMTP count
                        smtp_config['sent_today'] = smtp_config.get('sent_today', 0) + 1
                        self.root.after(0, lambda: self.update_smtp_display(smtp_index))
                        
                        self.thread_safe_log_message(f"✅ [{i}/{len(recipients)}] Sent to {recipient}")
                        
                        # Delay between emails
                        time.sleep(delay)
                        
                    except Exception as e:
                        fail_count += 1
                        self.thread_safe_log_message(f"❌ Failed to send to {recipient}: {str(e)}", is_error=True)
                        continue
                
                # Close connection
                smtp_connection.quit()
                self.thread_safe_log_message("✅ SMTP connection closed successfully")
                
                # Show results
                result_msg = f"Custom email sending completed!\n\nTotal: {len(recipients)}\nSent: {sent_count}\nFailed: {fail_count}"
                self.thread_safe_show_info("Email Sending Complete", result_msg)
                self.thread_safe_log_message(f"🎉 Custom email sending completed! Sent: {sent_count}, Failed: {fail_count}")
                
            except Exception as e:
                self.thread_safe_show_error("SMTP Error", f"SMTP error: {str(e)}")
                self.thread_safe_log_message(f"❌ SMTP error: {str(e)}", is_error=True)
                
        except Exception as e:
            self.thread_safe_show_error("Error", f"Unexpected error: {str(e)}")
            self.thread_safe_log_message(f"❌ Unexpected error: {str(e)}", is_error=True)
        finally:
            # Re-enable send buttons
            try:
                if hasattr(self, 'custom_send_button'):
                    self.custom_send_button.config(state='normal')
                if hasattr(self, 'custom_pause_button'):
                    self.custom_pause_button.config(state='disabled')
                if hasattr(self, 'custom_resume_button'):
                    self.custom_resume_button.config(state='disabled')
                if hasattr(self, 'template_send_button'):
                    self.template_send_button.config(state='normal')
            except Exception:
                pass
            self.is_sending = False
            self.thread_safe_update_status("Ready")

    def open_preview_window(self):
        """Open preview window for selected template"""
        selected_template = self.custom_template_var.get()
        if not selected_template:
            self.thread_safe_show_error("Error", "Please select a template first!")
            return
        
        try:
            # Sample recipient for preview
            sample_recipient = "preview@example.com"
            
            # Load template HTML
            template_html = self.get_template_html(selected_template)
            if not template_html:
                self.thread_safe_log_message(f"Could not load template HTML for {selected_template}", is_error=True)
                return
            
            self.thread_safe_log_message(f"🔍 Template HTML loaded: {len(template_html)} characters")
            self.thread_safe_log_message(f"🔍 Sample recipient: {sample_recipient}")
            
            # Replace tags with personalized data
            personalized_html = self.replace_tags(template_html, sample_recipient)
            
            self.thread_safe_log_message(f"🔍 Personalized HTML: {len(personalized_html)} characters")
            if "#PRICE#" in personalized_html or "#DATE#" in personalized_html:
                self.thread_safe_log_message("⚠️ Tags still present after replacement!")
                # Force replace tags manually as fallback
                self.thread_safe_log_message("🔄 Forcing manual tag replacement...")
                personalized_html = personalized_html.replace("#PRICE#", "$456.78")
                personalized_html = personalized_html.replace("#DATE#", "July 31, 2025 07:30 PM")
                personalized_html = personalized_html.replace("#NAME#", "John Smith")
                personalized_html = personalized_html.replace("#TFN#", "1 (800) 000-0000")
                personalized_html = personalized_html.replace("#EMAIL#", sample_recipient)
                self.thread_safe_log_message("✅ Manual tag replacement completed!")
            else:
                self.thread_safe_log_message("✅ Tags successfully replaced!")
            
            # Create temporary HTML file for preview
            with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.html', encoding='utf-8') as f:
                f.write(f"""
                <html>
                <head>
                    <meta charset="utf-8">
                    <title>Preview: {selected_template}</title>
                </head>
                <body style="margin: 20px; font-family: Arial, sans-serif;">
                    <h2 style="color: #007bff;">📧 Template Preview: {selected_template}</h2>
                    <p><strong>Sample Recipient:</strong> {sample_recipient}</p>
                    <hr style="margin: 20px 0;">
                    {personalized_html}
                </body>
                </html>
                """)
                preview_file = f.name
            
            # Open in default browser
            webbrowser.open(f'file://{preview_file}')
            self.thread_safe_log_message(f"✅ Preview opened for template: {selected_template}")
            
        except Exception as e:
            self.thread_safe_log_message(f"❌ Failed to preview template: {str(e)}", is_error=True)

    def get_template_html(self, template_name):
        """Get HTML content from template file"""
        try:
            # Try multiple possible template locations
            template_paths = [
                f"templates/{template_name}.py",
                f"New folder/templates/{template_name}.py",
                f"New folder\\templates\\{template_name}.py",
                f"{template_name}.py"
            ]
            
            template_path = None
            for path in template_paths:
                if os.path.exists(path):
                    template_path = path
                    break
            
            if not template_path:
                return None

            with open(template_path, 'r', encoding='utf-8') as f:
                template_content = f.read()
            
            # Look for HTML content in the template
            return self.extract_html_from_template(template_content, template_name)
            
        except Exception as e:
            self.thread_safe_log_message(f"Error loading template HTML: {str(e)}", is_error=True)
            return None

    def load_template_html_to_custom(self):
        """Load the HTML content of the selected template into the custom HTML tab"""
        selected_template = self.template_var.get()
        if not selected_template:
            self.log_message("No template selected to load HTML from.", is_error=True)
            return
        
        try:
            # Try multiple possible template locations
            template_paths = [
                f"templates/{selected_template}.py",
                f"New folder/templates/{selected_template}.py",
                f"New folder\\templates\\{selected_template}.py",
                f"{selected_template}.py"
            ]
            
            template_path = None
            for path in template_paths:
                if os.path.exists(path):
                    template_path = path
                    break
            
            if not template_path:
                    self.log_message(f"Template file not found: {selected_template}.py", is_error=True)
                    return

            with open(template_path, 'r', encoding='utf-8') as f:
                template_content = f.read()
            
            # Look for HTML content in the template
            html_content = self.extract_html_from_template(template_content, selected_template)
            
            if html_content:
                # Switch to custom HTML tab
                self.notebook.select(1)  # Index 1 is CUSTOM HTML tab
                
                # Clear existing content and insert template HTML
                self.html_text.delete('1.0', tk.END)
                self.html_text.insert('1.0', html_content)
                
                self.log_message(f"HTML content from {selected_template} loaded into custom HTML tab.")
            else:
                self.log_message(f"Could not extract HTML content from {selected_template}", is_error=True)
                
        except Exception as e:
            self.log_message(f"Failed to load template HTML: {str(e)}", is_error=True)

    def send_template_emails_threaded(self):
        """Send template emails in a separate thread"""
        if self.is_sending:
            self.log_message("Another send is already in progress", is_error=True)
            return
        self.is_sending = True
        self.stop_event.clear()
        try:
            if hasattr(self, 'template_send_button'):
                self.template_send_button.config(state='disabled')
            if hasattr(self, 'custom_send_button'):
                self.custom_send_button.config(state='disabled')
        except Exception:
            pass
        import threading
        threading.Thread(target=self.send_template_emails, daemon=True).start()

    def send_template_emails(self):
        """Send emails using selected template and recipient file"""
        if self.stop_event.is_set():
            return
        selected_template = self.template_var.get()
        if not selected_template:
            self.log_message("No template selected", is_error=True)
            return
        
        recipient_file = self.recipient_file_path.get() if hasattr(self, 'recipient_file_path') else ''
        if not recipient_file:
            self.log_message("No recipient file selected", is_error=True)
            return
        
        self.log_message(f"Starting to send template emails using {selected_template}")
        
        # Set button states for template sending
        try:
            if hasattr(self, 'template_send_button'):
                self.template_send_button.config(state='disabled')
            if hasattr(self, 'custom_pause_button'):
                self.custom_pause_button.config(state='normal')
            if hasattr(self, 'custom_resume_button'):
                self.custom_resume_button.config(state='disabled')
        except Exception:
            pass
        
        # Start template email sending in background thread
        import threading
        thread = threading.Thread(target=self._send_template_emails_thread, daemon=True)
        thread.start()
        
        # Show progress message
        self.log_message("Template email sending started in background thread. UI will remain responsive.")

    def _send_template_emails_thread(self):
        """Background thread for sending template emails"""
        try:
            # Resolve inputs inside the thread context
            selected_template = self.template_var.get() if hasattr(self, 'template_var') else ''
            recipient_file = self.recipient_file_path.get() if hasattr(self, 'recipient_file_path') else ''
            if not selected_template:
                self.thread_safe_log_message("No template selected", is_error=True)
                return
            if not recipient_file:
                self.thread_safe_log_message("No recipient file selected", is_error=True)
                return
            # Get SMTP settings from rotation system
            smtp_config, smtp_index = self.get_next_available_smtp()
            if not smtp_config:
                self.thread_safe_show_error("Error", "No available SMTP configurations! Check daily limits and enable status.")
                self.thread_safe_log_message("❌ No available SMTP configurations", is_error=True)
                return
            
            smtp_server = smtp_config['server'].strip()
            smtp_port = int(smtp_config['port'])
            smtp_username = smtp_config['username'].strip()
            smtp_password = smtp_config['password'].strip()
            from_name = smtp_config['from_name'].strip()
            
            if not smtp_username or not smtp_password:
                self.thread_safe_log_message("Please enter SMTP username and password!", is_error=True)
                self.thread_safe_show_error("Error", "Please enter SMTP username and password!")
                return
            
            # Read recipients
            recipients = []
            try:
                import pandas as pd
                if recipient_file.lower().endswith('.csv'):
                    df = pd.read_csv(recipient_file)
                    email_col = next((col for col in df.columns if 'email' in col.lower()), None)
                    if email_col:
                        recipients = df[email_col].dropna().astype(str).tolist()
                    else:
                        self.thread_safe_log_message("No email column found in CSV file!", is_error=True)
                        self.thread_safe_show_error("Error", "No email column found in CSV file!")
                        return
                elif recipient_file.lower().endswith('.txt'):
                    with open(recipient_file, 'r') as f:
                        recipients = [line.strip() for line in f if line.strip()]
                else:
                    self.thread_safe_log_message("Unsupported file type! Use CSV or TXT.", is_error=True)
                    self.thread_safe_show_error("Error", "Unsupported file type! Use CSV or TXT.")
                    return
                
                if not recipients:
                    self.thread_safe_log_message("No recipients found in file!", is_error=True)
                    self.thread_safe_show_error("Error", "No recipients found in file!")
                    return
                    
            except Exception as e:
                self.thread_safe_log_message(f"Failed to read recipient file: {str(e)}", is_error=True)
                self.thread_safe_show_error("Error", f"Failed to read recipient file: {str(e)}")
                return
            
            # Load template
            try:
                import importlib.util
                # Try multiple possible template locations
                # Improved template path detection
                template_paths = [
                    f"templates/{selected_template}.py",
                    f"New folder/templates/{selected_template}.py",
                    f"New folder\\templates\\{selected_template}.py",
                    f"{selected_template}.py",
                    os.path.join(os.path.dirname(__file__), "templates", f"{selected_template}.py"),
                    os.path.join(os.getcwd(), "templates", f"{selected_template}.py")
                ]
                
                template_path = None
                for path in template_paths:
                    if os.path.exists(path):
                        template_path = path
                        self.thread_safe_log_message(f"✅ Found template: {path}")
                        break
                
                if not template_path:
                    self.thread_safe_log_message(f"❌ Template file not found: {selected_template}.py", is_error=True)
                    self.thread_safe_log_message(f"Tried paths: {template_paths}", is_error=True)
                    return
                
                spec = importlib.util.spec_from_file_location(selected_template, template_path)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                
                # Check if template has send_email function
                if hasattr(module, 'send_email'):
                    send_func = module.send_email
                    # Call template's send function
                    send_func(recipients, [smtp_username], [smtp_password], smtp_server, smtp_port, from_name)
                    self.thread_safe_log_message(f"✅ Template emails sent using {selected_template}")
                else:
                    # Fallback: use create_email_body function
                    if hasattr(module, 'create_email_body'):
                        create_func = module.create_email_body
                        
                        # Send emails using template
                        sent_count = 0
                        fail_count = 0
                        
                        # Update initial status
                        self.thread_safe_update_status(f"Starting to send {len(recipients)} template emails using {smtp_server}...")
                        self.thread_safe_log_message(f"Starting to send {len(recipients)} template emails using SMTP: {smtp_server}:{smtp_port}")
                        self.root.after(0, lambda: self.progress_var.set("0/" + str(len(recipients))))
                        
                        import smtplib
                        from email.mime.multipart import MIMEMultipart
                        from email.mime.text import MIMEText
                        
                        # Better SMTP connection with error handling
                        try:
                            server = smtplib.SMTP(smtp_server, smtp_port, timeout=30)
                            server.starttls()
                            server.login(smtp_username, smtp_password)
                            self.thread_safe_log_message(f"✅ SMTP connection established with {smtp_server}:{smtp_port} (User: {smtp_username})")
                        except smtplib.SMTPAuthenticationError:
                            self.thread_safe_log_message(f"❌ SMTP Authentication failed for {smtp_server}. Check username/password.", is_error=True)
                            return
                        except smtplib.SMTPConnectError:
                            self.thread_safe_log_message(f"❌ SMTP Connection failed for {smtp_server}:{smtp_port}. Check server/port.", is_error=True)
                            return
                        except Exception as e:
                            self.thread_safe_log_message(f"❌ SMTP Error: {str(e)}", is_error=True)
                            return
                        
                        # Send emails using template
                        for i, recipient in enumerate(recipients, 1):
                            if self.stop_event.is_set():
                                self.thread_safe_log_message("⛔ Sending stopped by user")
                                break
                            
                            # Check for pause
                            while self.pause_event.is_set():
                                time.sleep(0.5)  # Wait while paused
                                if self.stop_event.is_set():
                                    self.thread_safe_log_message("⛔ Sending stopped while paused")
                                    break
                            
                            if self.stop_event.is_set():
                                break
                            try:
                                # Generate template HTML
                                html_content = create_func(recipient, {
                                    'server': smtp_server,
                                    'port': smtp_port,
                                    'sender': smtp_username,
                                    'password': smtp_password,
                                    'tfn': '1 (800) 000-0000'
                                })
                                
                                # Replace tags in template HTML
                                personalized_html = self.replace_tags(html_content, recipient)
                                
                                # Replace tags in from_name
                                self.thread_safe_log_message(f"🔍 Original from_name: '{from_name}'")
                                personalized_from_name = self.replace_tags(from_name, recipient)
                                self.thread_safe_log_message(f"🔍 Personalized from_name: '{personalized_from_name}'")
                                
                                # Create message
                                msg = MIMEMultipart('alternative')
                                msg['From'] = f"{personalized_from_name} <{smtp_username}>"
                                msg['To'] = recipient
                                msg['Subject'] = f"Your {selected_template} Email"
                                
                                # Validate email headers
                                if not self.validate_email_headers(msg):
                                    self.thread_safe_log_message(f"❌ Email headers validation failed for {recipient}", is_error=True)
                                    continue
                                
                                # Get HTML type selection from Custom HTML tab
                                html_type = self.custom_html_as_var.get() if hasattr(self, 'custom_html_as_var') else "Inline (default)"
                                self.thread_safe_log_message(f"🔍 Template Email - HTML Type Selected: '{html_type}'")
                                
                                # Handle different email types
                                if html_type == "PDF Attachment":
                                    self.thread_safe_log_message(f"📎 Creating PDF attachment for {recipient}")
                                    try:
                                        # Import PDF conversion function
                                        from simple_pdf_converter import convert_html_to_pdf
                                        
                                        # Create PDF from HTML
                                        pdf_file_path = convert_html_to_pdf(personalized_html, f"Your {selected_template} Email", recipient)
                                        
                                        if pdf_file_path and os.path.exists(pdf_file_path):
                                            # Add PDF as attachment
                                            with open(pdf_file_path, "rb") as f:
                                                pdf_part = MIMEApplication(f.read(), _subtype="pdf")
                                                pdf_part.add_header(
                                                    "Content-Disposition",
                                                    "attachment",
                                                    filename=f"{selected_template}_email.pdf"
                                                )
                                                msg.attach(pdf_part)
                                            
                                            # Add plain text version
                                            msg.attach(MIMEText(f"Please find your {selected_template} email attached as PDF.", 'plain'))
                                            self.thread_safe_log_message(f"✅ PDF created and attached for {recipient}")
                                        else:
                                            self.thread_safe_log_message(f"❌ Failed to create PDF for {recipient}", is_error=True)
                                            # Fallback to inline HTML
                                            msg.attach(MIMEText(personalized_html, 'html'))
                                    except Exception as e:
                                        self.thread_safe_log_message(f"❌ PDF creation failed for {recipient}: {str(e)}", is_error=True)
                                        # Fallback to inline HTML
                                        msg.attach(MIMEText(personalized_html, 'html'))
                                        
                                elif html_type == "Image Attachment":
                                    self.thread_safe_log_message(f"🖼️ Creating image attachment for {recipient}")
                                    try:
                                        # Import image conversion function
                                        from simple_pdf_converter import convert_html_to_image
                                        from email.mime.image import MIMEImage
                                        
                                        # Create image from HTML
                                        image_file_path = convert_html_to_image(personalized_html, f"Your {selected_template} Email", recipient)
                                        
                                        if image_file_path and os.path.exists(image_file_path):
                                            # Add image as attachment using MIMEImage
                                            with open(image_file_path, "rb") as f:
                                                image_part = MIMEImage(f.read())
                                                image_part.add_header(
                                                    "Content-Disposition",
                                                    "attachment",
                                                    filename=f"{selected_template}_email.png"
                                                )
                                                msg.attach(image_part)
                                            
                                            # Add plain text version
                                            msg.attach(MIMEText(f"Please find your {selected_template} email attached as image.", 'plain'))
                                            self.thread_safe_log_message(f"✅ Image created and attached for {recipient}")
                                        else:
                                            self.thread_safe_log_message(f"❌ Failed to create image for {recipient}", is_error=True)
                                            # Fallback to inline HTML
                                            msg.attach(MIMEText(personalized_html, 'html'))
                                    except Exception as e:
                                        self.thread_safe_log_message(f"❌ Image creation failed for {recipient}: {str(e)}", is_error=True)
                                        # Fallback to inline HTML
                                        msg.attach(MIMEText(personalized_html, 'html'))
                                        
                                else:
                                    # Default: Inline HTML
                                    self.thread_safe_log_message(f"📄 Sending inline HTML for {recipient}")
                                    msg.attach(MIMEText(personalized_html, 'html'))
                                
                                # Send email
                                server.sendmail(smtp_username, recipient, msg.as_string())
                                sent_count += 1
                                
                                # Increment daily count for this SMTP
                                smtp_config['sent_today'] = smtp_config.get('sent_today', 0) + 1
                                
                                # Update SMTP UI display
                                self.root.after(0, lambda: self.update_smtp_display(smtp_index))
                                
                                # Update status bar with sent count and SMTP info
                                self.thread_safe_update_status(f"Sent: {sent_count}/{len(recipients)} emails via {smtp_server}")
                                self.root.after(0, lambda: self.progress_var.set(f"{sent_count}/{len(recipients)}"))
                                self.thread_safe_log_message(f"📧 [{sent_count}/{len(recipients)}] Sent to {recipient} via {smtp_server}")
                                
                                # Small delay responsive to stop
                                import time
                                delay_step = 0
                                while delay_step < 1 and not self.stop_event.is_set():
                                    time.sleep(0.2)
                                    delay_step += 0.2
                                
                            except Exception as e:
                                fail_count += 1
                                self.thread_safe_log_message(f"Failed to send to {recipient}: {str(e)}", is_error=True)
                                continue
                        
                        # Close SMTP connection
                        try:
                            server.quit()
                        except:
                            pass
                        
                        # Show results in status bar only
                        result_msg = f"✅ Template emails {'stopped' if self.stop_event.is_set() else 'sent'}! Total: {len(recipients)}, Sent: {sent_count}, Failed: {fail_count} via {smtp_server}"
                        self.thread_safe_log_message(result_msg)
                        
                        # Update final status
                        self.thread_safe_update_status(f"✅ Completed: {sent_count}/{len(recipients)} emails sent via {smtp_server}")
                        self.root.after(0, lambda: self.progress_var.set(""))
                        
                    else:
                        self.thread_safe_log_message(f"❌ Template {selected_template} has no send_email or create_email_body function!", is_error=True)
                        
            except Exception as e:
                self.thread_safe_log_message(f"❌ Failed to load template {selected_template}: {str(e)}", is_error=True)
                
        except Exception as e:
            self.thread_safe_log_message(f"❌ Failed to send template emails: {str(e)}", is_error=True)
        finally:
            self.is_sending = False
            try:
                if hasattr(self, 'template_send_button'):
                    self.root.after(0, lambda: self.template_send_button.config(state='normal'))
                if hasattr(self, 'custom_pause_button'):
                    self.root.after(0, lambda: self.custom_pause_button.config(state='disabled'))
                if hasattr(self, 'custom_resume_button'):
                    self.root.after(0, lambda: self.custom_resume_button.config(state='disabled'))
                if hasattr(self, 'custom_send_button'):
                    self.root.after(0, lambda: self.custom_send_button.config(state='normal'))
            except Exception:
                pass

    def replace_tags(self, html, recipient_email=None):
        """Replace #NAME#, #DATE#, #PRICE#, #TFN#, #EMAIL# tags with personalized data from CSV"""
        
        # Load personalized data from CSV
        personalized_data = {}
        try:
            import pandas as pd
            if os.path.exists("personalized_data.csv"):
                df = pd.read_csv("personalized_data.csv")
                # Find the row with matching email
                if recipient_email and 'email' in df.columns:
                    matching_row = df[df['email'] == recipient_email]
                    if not matching_row.empty:
                        row = matching_row.iloc[0]
                        personalized_data = {
                            'name': row.get('name', 'Unknown'),
                            'price': row.get('price', '$0.00'),
                            'date': row.get('date', 'Unknown Date'),
                            'email': recipient_email
                        }
                        # Debug: Log personalized data found (only for first few emails to avoid spam)
                        if hasattr(self, 'thread_safe_log_message'):
                            if recipient_email and recipient_email.endswith('@example.com'):
                                self.thread_safe_log_message(f"✅ Found personalized data for {recipient_email}: {personalized_data}")
                        else:
                            if recipient_email and recipient_email.endswith('@example.com'):
                                self.log_message(f"✅ Found personalized data for {recipient_email}: {personalized_data}")
                else:
                    if hasattr(self, 'thread_safe_log_message'):
                        self.thread_safe_log_message(f"⚠️ No matching data found for {recipient_email} in CSV")
                    else:
                        self.log_message(f"⚠️ No matching data found for {recipient_email} in CSV")
            else:
                if hasattr(self, 'thread_safe_log_message'):
                    self.thread_safe_log_message("personalized_data.csv file not found, using random values")
                else:
                    self.log_message("personalized_data.csv file not found, using random values")
        except Exception as e:
            if hasattr(self, 'thread_safe_log_message'):
                self.thread_safe_log_message(f"Error loading personalized data: {str(e)}", is_error=True)
            else:
                self.log_message(f"Error loading personalized data: {str(e)}", is_error=True)
        
        # Use personalized data if available, otherwise use random values
        if personalized_data:
            name = personalized_data.get('name', 'Unknown')
            price = personalized_data.get('price', '$0.00')
            date = personalized_data.get('date', 'Unknown Date')
            # Add all dynamic tags from CSV
            intro_phrase = personalized_data.get('intro_phrase', 'Thank you for choosing')
            firm_name = personalized_data.get('firm_name', 'Digital Payments LLC')
            payment_method = personalized_data.get('payment_method', 'PYPL ****1234')
            full_name = personalized_data.get('full_name', 'John Smith')
            address = personalized_data.get('address', '123 Main St, New York, NY 10001')
            quote = personalized_data.get('quote', 'Your only limit is your mind.')
        else:
            # If no personalized data found, get random row from CSV
            try:
                import pandas as pd
                if os.path.exists("personalized_data.csv"):
                    df = pd.read_csv("personalized_data.csv")
                    if len(df) > 0:
                        # Get random row
                        random_row = df.sample(n=1).iloc[0]
                        name = random_row.get('name', 'Unknown')
                        price = random_row.get('price', '$0.00')
                        date = random_row.get('date', 'Unknown Date')
                        intro_phrase = random_row.get('intro_phrase', 'Thank you for choosing')
                        firm_name = random_row.get('firm_name', 'Digital Payments LLC')
                        payment_method = random_row.get('payment_method', 'PYPL ****1234')
                        full_name = random_row.get('full_name', 'John Smith')
                        address = random_row.get('address', '123 Main St, New York, NY 10001')
                        quote = random_row.get('quote', 'Your only limit is your mind.')
                    else:
                        # Fallback to hardcoded values
                        name = "John Smith"
                        price = "$456.78"
                        date = datetime.datetime.now().strftime("%B %d, %Y %I:%M %p")
                        intro_phrase = "Thank you for choosing"
                        firm_name = "Digital Payments LLC"
                        payment_method = "PYPL ****1234"
                        full_name = "John Smith"
                        address = "123 Main St, New York, NY 10001"
                        quote = "Your only limit is your mind."
                else:
                    # Fallback to hardcoded values
                    name = "John Smith"
                    price = "$456.78"
                    date = datetime.datetime.now().strftime("%B %d, %Y %I:%M %p")
                    intro_phrase = "Thank you for choosing"
                    firm_name = "Digital Payments LLC"
                    payment_method = "PYPL ****1234"
                    full_name = "John Smith"
                    address = "123 Main St, New York, NY 10001"
                    quote = "Your only limit is your mind."
            except Exception as e:
                # Fallback to hardcoded values
                name = "John Smith"
                price = "$456.78"
                date = datetime.datetime.now().strftime("%B %d, %Y %I:%M %p")
                intro_phrase = "Thank you for choosing"
                firm_name = "Digital Payments LLC"
                payment_method = "PYPL ****1234"
                full_name = "John Smith"
                address = "123 Main St, New York, NY 10001"
                quote = "Your only limit is your mind."
        
        # Try to get TFN from different possible variables
        tfn_val = "1 (800) 000-0000"  # Default value
        try:
            if hasattr(self, 'custom_tfn_var') and self.custom_tfn_var:
                tfn_val = self.custom_tfn_var.get()
            elif hasattr(self, 'tfn_var') and self.tfn_var:
                tfn_val = self.tfn_var.get()
        except:
            pass
        
        # Debug: Log the values being used (only for preview/example emails)
        if recipient_email and (recipient_email.endswith('@example.com') or 'test' in recipient_email.lower()):
            if hasattr(self, 'thread_safe_log_message'):
                self.thread_safe_log_message(f"🔍 Tag replacement values - Name: {name}, Date: {date}, Price: {price}, TFN: {tfn_val}, Email: {recipient_email}")
            else:
                self.log_message(f"🔍 Tag replacement values - Name: {name}, Date: {date}, Price: {price}, TFN: {tfn_val}, Email: {recipient_email}")
        
        # Debug: Check if tags are present in HTML (only for preview)
        if recipient_email and (recipient_email.endswith('@example.com') or 'test' in recipient_email.lower()):
            tags_found = []
            if "#NAME#" in html or "#name#" in html or "#Name#" in html:
                tags_found.append("NAME")
            if "#DATE#" in html or "#date#" in html or "#Date#" in html:
                tags_found.append("DATE")
            if "#PRICE#" in html or "#price#" in html or "#Price#" in html:
                tags_found.append("PRICE")
            if "#TFN#" in html or "#tfn#" in html or "#Tfn#" in html:
                tags_found.append("TFN")
            if "#EMAIL#" in html or "#email#" in html or "#Email#" in html:
                tags_found.append("EMAIL")
            
            if tags_found:
                if hasattr(self, 'thread_safe_log_message'):
                    self.thread_safe_log_message(f"🏷️ Tags found in HTML: {', '.join(tags_found)}")
                else:
                    self.log_message(f"🏷️ Tags found in HTML: {', '.join(tags_found)}")
        
        # Replace tags (case-insensitive) - FIXED VERSION
        original_html = html
        
        # NAME tag replacement - Random name (not email name)
        html = html.replace("#NAME#", name)
        html = html.replace("#name#", name)
        html = html.replace("#Name#", name)
        
        # DATE tag replacement
        html = html.replace("#DATE#", date)
        html = html.replace("#date#", date)
        html = html.replace("#Date#", date)
        
        # PRICE tag replacement
        html = html.replace("#PRICE#", price)
        html = html.replace("#price#", price)
        html = html.replace("#Price#", price)
        
        # TFN tag replacement
        html = html.replace("#TFN#", tfn_val)
        html = html.replace("#tfn#", tfn_val)
        html = html.replace("#Tfn#", tfn_val)
        
        # EMAIL tag replacement - Receiver's email
        if recipient_email:
            html = html.replace("#EMAIL#", recipient_email)
            html = html.replace("#email#", recipient_email)
            html = html.replace("#Email#", recipient_email)
        
        # DYNAMIC TAGS replacement from CSV
        html = html.replace("#intro_phrase#", intro_phrase)
        html = html.replace("#firm_name#", firm_name)
        html = html.replace("#payment_method#", payment_method)
        html = html.replace("#full_name#", full_name)
        html = html.replace("#get_random_address()#", address)
        html = html.replace("#get_random_quote()#", quote)
        
        # Also replace receiver_email tag
        if recipient_email:
            html = html.replace("#receiver_email#", recipient_email)
        
        # Debug: Check if replacement actually happened (only for preview)
        if recipient_email and (recipient_email.endswith('@example.com') or 'test' in recipient_email.lower()):
            if html != original_html:
                if hasattr(self, 'thread_safe_log_message'):
                    self.thread_safe_log_message("✅ Tags were successfully replaced!")
                else:
                    self.log_message("✅ Tags were successfully replaced!")
            else:
                if hasattr(self, 'thread_safe_log_message'):
                    self.thread_safe_log_message("❌ No tags were replaced - content unchanged")
                else:
                    self.log_message("❌ No tags were replaced - content unchanged")
        
        return html

    def validate_email_headers(self, msg):
        """Validate email headers to prevent RFC compliance issues"""
        try:
            # Ensure subject is properly formatted
            if 'Subject' in msg:
                subject = msg['Subject']
                if not subject or len(subject.strip()) == 0:
                    msg['Subject'] = "No Subject"
                elif len(subject) > 998:  # RFC 5322 limit
                    msg['Subject'] = subject[:995] + "..."
            
            # Ensure From is properly formatted
            if 'From' in msg:
                from_header = msg['From']
                if not from_header or '@' not in from_header:
                    self.thread_safe_log_message("⚠️ Invalid From header format", is_error=True)
            
            # Ensure To is properly formatted
            if 'To' in msg:
                to_header = msg['To']
                if not to_header or '@' not in to_header:
                    self.thread_safe_log_message("⚠️ Invalid To header format", is_error=True)
            
            return True
        except Exception as e:
            self.thread_safe_log_message(f"❌ Header validation failed: {str(e)}", is_error=True)
            return False

    def test_tag_replacement(self):
        """Test function to verify tag replacement is working"""
        test_html = """
        <html>
        <body>
        <h1>Hello #NAME#</h1>
        <p>Your price is #PRICE#</p>
        <p>Date: #DATE#</p>
        <p>Email: #EMAIL#</p>
        <p>Call: #TFN#</p>
        </body>
        </html>
        """
        
        test_email = "test@example.com"
        result = self.replace_tags(test_html, test_email)
        
        self.thread_safe_log_message("🧪 Testing tag replacement...")
        self.thread_safe_log_message(f"Original: {test_html[:100]}...")
        self.thread_safe_log_message(f"Result: {result[:100]}...")
        
        if "#NAME#" in result or "#PRICE#" in result or "#DATE#" in result:
            self.thread_safe_log_message("❌ Tag replacement failed!")
        else:
            self.thread_safe_log_message("✅ Tag replacement working!")
        
        return result

    def test_preview_with_tags(self):
        """Test preview with hardcoded tag replacement"""
        selected_template = self.template_var.get()
        if not selected_template:
            self.thread_safe_log_message("❌ No template selected for testing", is_error=True)
            return
        
        self.thread_safe_log_message(f"🧪 Testing preview with hardcoded tags for: {selected_template}")
        
        # Load template HTML
        template_html = self.get_template_html(selected_template)
        if not template_html:
            self.thread_safe_log_message(f"❌ Could not load template HTML for {selected_template}", is_error=True)
            return
        
        # Force replace all tags with hardcoded values
        personalized_html = template_html
        personalized_html = personalized_html.replace("#PRICE#", "$456.78")
        personalized_html = personalized_html.replace("#DATE#", "July 31, 2025 07:30 PM")
        personalized_html = personalized_html.replace("#NAME#", "John Smith")
        personalized_html = personalized_html.replace("#TFN#", "1 (800) 000-0000")
        personalized_html = personalized_html.replace("#EMAIL#", "test@example.com")
        
        # Also replace lowercase and mixed case versions
        personalized_html = personalized_html.replace("#price#", "$456.78")
        personalized_html = personalized_html.replace("#date#", "July 31, 2025 07:30 PM")
        personalized_html = personalized_html.replace("#name#", "John Smith")
        personalized_html = personalized_html.replace("#tfn#", "1 (800) 000-0000")
        personalized_html = personalized_html.replace("#email#", "test@example.com")
        
        self.thread_safe_log_message("✅ Hardcoded tag replacement completed!")
        
        # Create preview
        try:
            with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.html', encoding='utf-8') as f:
                f.write(f"""
                <html>
                <head>
                    <meta charset="utf-8">
                    <title>Test Preview: {selected_template}</title>
                </head>
                <body style="margin: 20px; font-family: Arial, sans-serif;">
                    <h2 style="color: #007bff;">🧪 Test Preview: {selected_template}</h2>
                    <p><strong>Note:</strong> This is a test with hardcoded tag replacement</p>
                    <hr style="margin: 20px 0;">
                    {personalized_html}
                </body>
                </html>
                """)
                preview_file = f.name
            
            # Open in default browser
            webbrowser.open(f'file://{preview_file}')
            self.thread_safe_log_message(f"✅ Test preview opened for template: {selected_template}")
            
        except Exception as e:
            self.thread_safe_log_message(f"❌ Failed to create test preview: {str(e)}", is_error=True)

    def test_sender_name_replacement(self):
        """Test function to verify sender name tag replacement"""
        test_sender_name = "#NAME#"
        test_email = "test@example.com"
        
        self.thread_safe_log_message(f"🧪 Testing sender name replacement...")
        self.thread_safe_log_message(f"🔍 Original sender name: '{test_sender_name}'")
        self.thread_safe_log_message(f"🔍 Test email: '{test_email}'")
        
        result = self.replace_tags(test_sender_name, test_email)
        
        self.thread_safe_log_message(f"🔍 Result: '{result}'")
        
        if result != test_sender_name:
            self.thread_safe_log_message(f"✅ Sender name tag replacement working!")
        else:
            self.thread_safe_log_message(f"❌ Sender name tag replacement failed!")

    def check_from_name_field(self):
        """Check what's in the from name field"""
        self.thread_safe_log_message(f"🔍 Checking from name field...")
        
        if hasattr(self, 'custom_from_name_var'):
            custom_name = self.custom_from_name_var.get().strip()
            self.thread_safe_log_message(f"🔍 Custom from name field value: '{custom_name}'")
            
            if custom_name:
                self.thread_safe_log_message(f"✅ Custom from name is set to: '{custom_name}'")
            else:
                self.thread_safe_log_message(f"⚠️ Custom from name field is empty")
        else:
            self.thread_safe_log_message(f"❌ Custom from name field doesn't exist!")
        
        # Also check SMTP config
        try:
            smtp_config, smtp_index = self.get_next_available_smtp()
            if smtp_config:
                smtp_name = smtp_config.get('from_name', 'AT Mailer Pro').strip()
                self.thread_safe_log_message(f"🔍 SMTP from name: '{smtp_name}'")
            else:
                self.thread_safe_log_message(f"❌ No SMTP config available")
        except Exception as e:
            self.thread_safe_log_message(f"❌ Error checking SMTP config: {str(e)}")

    def set_test_from_name(self):
        """Set a test from name to verify it works"""
        if hasattr(self, 'custom_from_name_var'):
            self.custom_from_name_var.set("Test Company Name")
            self.thread_safe_log_message(f"✅ Set test from name to: 'Test Company Name'")
            self.thread_safe_log_message(f"🔍 Now try sending an email and check if it shows 'Test Company Name' instead of 'AT Mailer Pro'")
        else:
            self.thread_safe_log_message(f"❌ Custom from name field doesn't exist!")

    def check_attachment_libraries(self):
        """Check if required libraries for attachments are available"""
        self.thread_safe_log_message(f"🔧 Checking attachment libraries...")
        
        # Check PDF libraries
        try:
            import pdfkit
            self.thread_safe_log_message(f"✅ pdfkit available for PDF creation")
        except ImportError:
            self.thread_safe_log_message(f"❌ pdfkit not available - PDF creation may fail")
        
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.platypus import SimpleDocTemplate, Paragraph
            self.thread_safe_log_message(f"✅ ReportLab available for PDF fallback")
        except ImportError:
            self.thread_safe_log_message(f"❌ ReportLab not available - PDF creation will fail")
        
        # Check Image libraries
        try:
            import imgkit
            self.thread_safe_log_message(f"✅ imgkit available for image creation")
        except ImportError:
            self.thread_safe_log_message(f"❌ imgkit not available - image creation may fail")
        
        try:
            from PIL import Image, ImageDraw
            self.thread_safe_log_message(f"✅ Pillow available for image fallback")
        except ImportError:
            self.thread_safe_log_message(f"❌ Pillow not available - image creation will fail")
        
        # Check MIME modules
        try:
            from email.mime.application import MIMEApplication
            from email.mime.image import MIMEImage
            self.thread_safe_log_message(f"✅ MIME modules available for attachments")
        except ImportError:
            self.thread_safe_log_message(f"❌ MIME modules not available - attachments will fail")

    def fix_rgb_colors_in_html(self, html_content):
        """Fix RGB colors in HTML content by converting to hex format"""
        try:
            import re
            
            # Convert rgb(r, g, b) to hex
            def rgb_to_hex(match):
                try:
                    r = int(match.group(1))
                    g = int(match.group(2))
                    b = int(match.group(3))
                    hex_color = f"#{r:02x}{g:02x}{b:02x}".upper()
                    return f"color: {hex_color}"
                except:
                    return match.group(0)
            
            # Fix color: rgb(r, g, b)
            fixed_html = re.sub(r'color:\s*rgb\((\d+),\s*(\d+),\s*(\d+)\)', rgb_to_hex, html_content)
            
            # Fix background-color: rgb(r, g, b)
            fixed_html = re.sub(r'background-color:\s*rgb\((\d+),\s*(\d+),\s*(\d+)\)', 
                              lambda m: f"background-color: #{int(m.group(1)):02x}{int(m.group(2)):02x}{int(m.group(3)):02x}".upper(), fixed_html)
            
            # Fix style="color: rgb(r, g, b)"
            fixed_html = re.sub(r'style="[^"]*color:\s*rgb\((\d+),\s*(\d+),\s*(\d+)\)[^"]*"', 
                              lambda m: m.group(0).replace(f"rgb({m.group(1)}, {m.group(2)}, {m.group(3)})", 
                                                         f"#{int(m.group(1)):02x}{int(m.group(2)):02x}{int(m.group(3)):02x}".upper()), fixed_html)
            
            return fixed_html
            
        except Exception as e:
            self.thread_safe_log_message(f"⚠️ RGB color fix error: {str(e)}")
            return html_content

    def preview_html_mode(self):
        """Preview how HTML will be processed based on checkbox"""
        html_content = self.html_text.get('1.0', tk.END).strip()
        if not html_content:
            self.thread_safe_log_message("❌ No HTML content to preview", is_error=True)
            return
        
        try:
            # Fix RGB colors before preview
            fixed_html = self.fix_rgb_colors_in_html(html_content)
            if fixed_html != html_content:
                self.thread_safe_log_message("🔧 Fixed RGB colors in HTML for preview")
            
            send_as_html = getattr(self, 'send_as_html_var', None)
            if send_as_html and send_as_html.get():
                # Process as HTML
                test_email = "test@example.com"
                processed_html = self.replace_tags(fixed_html, test_email)
                self.thread_safe_log_message(f"📄 HTML MODE: Will send formatted HTML output")
                self.thread_safe_log_message(f"🔍 Preview: {processed_html[:200]}...")
            else:
                # Raw HTML code
                processed_html = fixed_html
                self.thread_safe_log_message(f"📄 RAW MODE: Will send HTML code as text")
                self.thread_safe_log_message(f"🔍 Preview: {fixed_html[:200]}...")
            
            self.thread_safe_log_message(f"💡 Use checkbox to toggle between HTML output and raw code")
            
        except Exception as e:
            self.thread_safe_log_message(f"❌ Preview error: {str(e)}", is_error=True)

    def show_loaded_templates(self):
        """Show all loaded templates in a popup"""
        templates = self.template_combo['values']
        if templates:
            template_list = "\n".join([f"• {template}" for template in templates])
            message = f"📋 Loaded Templates ({len(templates)} total):\n\n{template_list}"
            
            # Create a popup window to show templates
            popup = tk.Toplevel(self.root)
            popup.title("Loaded Templates")
            popup.geometry("400x500")
            popup.resizable(True, True)
            
            # Add scrollable text widget
            text_widget = scrolledtext.ScrolledText(
                popup,
                wrap=tk.WORD,
                font=('Segoe UI', 10),
                bg='#f0f0f0',
                fg='#333333'
            )
            text_widget.pack(fill='both', expand=True, padx=10, pady=10)
            text_widget.insert('1.0', message)
            text_widget.config(state='disabled')
            
            # Close button
            ttk.Button(
                popup,
                text="Close",
                command=popup.destroy,
                style='TButton'
            ).pack(pady=10)
        else:
            self.thread_safe_log_message("❌ No templates loaded!", is_error=True)

    def test_template_loading(self):
        """Test function to verify template loading is working"""
        selected_template = self.template_var.get()
        if not selected_template:
            self.thread_safe_log_message("❌ No template selected for testing", is_error=True)
            return
        
        self.thread_safe_log_message(f"🧪 Testing template loading for: {selected_template}")
        
        # Test template HTML extraction
        template_html = self.get_template_html(selected_template)
        if template_html:
            self.thread_safe_log_message(f"✅ Template HTML loaded: {len(template_html)} characters")
            self.thread_safe_log_message(f"🔍 HTML preview: {template_html[:200]}...")
            
            # Test tag replacement
            test_email = "test@example.com"
            personalized_html = self.replace_tags(template_html, test_email)
            
            if "#PRICE#" in personalized_html or "#DATE#" in personalized_html:
                self.thread_safe_log_message("❌ Tags still present after replacement!")
                self.thread_safe_log_message(f"🔍 Found tags: {[tag for tag in ['#PRICE#', '#DATE#', '#NAME#', '#EMAIL#', '#TFN#'] if tag in personalized_html]}")
            else:
                self.thread_safe_log_message("✅ Tags successfully replaced!")
        else:
            self.thread_safe_log_message(f"❌ Failed to load template HTML for {selected_template}", is_error=True)

    def check_spammy_content(self, subject, html, plain):
        """Check for spammy content in email"""
        spam_words = [
            'free', 'buy now', 'click here', 'urgent', 'winner', 'congratulations', 'risk-free', 'guarantee',
            'act now', 'limited time', 'offer expires', 'order now', 'special promotion', 'no obligation',
            'call now', 'apply now', 'exclusive deal', '100% satisfied', 'money back', 'credit card',
            'cheap', 'discount', 'save big', 'amazing', 'miracle', 'no cost', 'prize', 'winner', 'cash',
            'investment', 'income', 'earn', 'extra cash', 'work from home', 'double your', 'lose weight',
            'viagra', 'cialis', 'luxury', 'billion', 'million', 'urgent', 'act now', 'guaranteed', 'unsubscribe'
        ]
        found = set()
        content = f"{subject}\n{html}\n{plain}".lower()
        for word in spam_words:
            if word in content:
                found.add(word)
        return found

    def setup_help_tab(self):
        """Setup help tab with SPF/DKIM information"""
        help_tab = ttk.Frame(self.notebook)
        self.notebook.add(help_tab, text="USER INFO")
        
        help_text = scrolledtext.ScrolledText(
            help_tab, 
            wrap=tk.WORD, 
            height=30, 
            font=('Consolas', 10), 
            bg='#181c24', 
            fg='#00FFB3'
        )
        help_text.pack(fill='both', expand=True, padx=20, pady=20)
        
        help_content = """
=== SPF, DKIM, DMARC Setup Guide ===

1. SPF (Sender Policy Framework):
   - Add a TXT record to your domain's DNS:
     v=spf1 include:your-smtp-domain.com ~all
   - Example for Gmail: v=spf1 include:_spf.google.com ~all

2. DKIM (DomainKeys Identified Mail):
   - Enable DKIM in your email provider's settings (e.g. Google Workspace, Outlook, Zoho, etc.)
   - Add the provided DKIM public key as a TXT record in your DNS.

3. DMARC (Domain-based Message Authentication, Reporting & Conformance):
   - Add a TXT record to your DNS:
     Name: _dmarc.yourdomain.com
     Value: v=DMARC1; p=none; rua=mailto:your@email.com

4. Test your setup:
   - Use https://www.mail-tester.com/ to check your email's spam score and authentication.

5. Tips:
   - Always use a real domain and mailbox for best deliverability.
   - Avoid using free/public SMTPs for bulk mailing.
   - Rotate content and sender if sending in bulk.

For more help, search: 'SPF DKIM DMARC setup for <your provider>'
        """
        
        help_text.insert('1.0', help_content)
        help_text.config(state='disabled')

    def log_message(self, message, is_error=False):
        """Log messages to status bar only - no popups"""
        # Update status bar for all messages
        if hasattr(self, 'status_var'):
            self.status_var.set(message[:80] + "..." if len(message) > 80 else message)
        
        # Update status label if exists
        if hasattr(self, 'status_label'):
            self.status_label.config(text=message[:50] + "..." if len(message) > 50 else message)
        
        # Print to terminal for debugging
        print(f"[{'ERROR' if is_error else 'INFO'}] {message}")
        
        # Only show popup for critical errors that need user attention
        if is_error and ("connection" in message.lower() or "authentication" in message.lower() or "smtp" in message.lower()):
            messagebox.showerror("SMTP Error", message)

    def thread_safe_log_message(self, message, is_error=False):
        """Thread-safe version of log_message"""
        self.root.after(0, lambda: self.log_message(message, is_error))
        
        # Also update status bar for real-time updates
        if hasattr(self, 'status_var'):
            self.root.after(0, lambda: self.status_var.set(message[:60] + "..." if len(message) > 60 else message))

    def thread_safe_show_error(self, title, message):
        """Thread-safe error message box"""
        self.root.after(0, lambda: messagebox.showerror(title, message))

    def thread_safe_show_info(self, title, message):
        """Thread-safe info message box"""
        self.root.after(0, lambda: messagebox.showinfo(title, message))

    def thread_safe_update_status(self, message):
        """Thread-safe version of updating the status bar"""
        self.root.after(0, lambda: self.status_var.set(message))

    def stop_sending(self):
        """Signal the sending threads to stop gracefully"""
        try:
            self.stop_event.set()
            self.log_message("Stop requested. Finishing current email and stopping...")
            # Reset button states
            self.custom_send_button.config(state='normal')
            self.custom_pause_button.config(state='disabled')
            self.custom_resume_button.config(state='disabled')
        except Exception:
            pass

    def pause_sending(self):
        """Pause the sending process"""
        try:
            self.pause_event.set()
            self.log_message("⏸️ Sending paused. Click 'Resume' to continue...")
            # Update button states
            self.custom_pause_button.config(state='disabled')
            self.custom_resume_button.config(state='normal')
        except Exception as e:
            self.log_message(f"Error pausing: {str(e)}", is_error=True)

    def resume_sending(self):
        """Resume the sending process"""
        try:
            self.pause_event.clear()
            self.log_message("▶️ Sending resumed...")
            # Update button states
            self.custom_pause_button.config(state='normal')
            self.custom_resume_button.config(state='disabled')
        except Exception as e:
            self.log_message(f"Error resuming: {str(e)}", is_error=True)

    # ==================== DATA SPLITTER METHODS ====================
    
    def select_splitter_file(self):
        """Select file for data splitting"""
        file_path = filedialog.askopenfilename(
            title="Select CSV or TXT File to Split",
            filetypes=[("CSV files", "*.csv"), ("Text files", "*.txt"), ("All files", "*.*")]
        )
        if file_path:
            self.splitter_file_path.set(file_path)
            self.update_splitter_status(f"Selected file: {os.path.basename(file_path)}")
            self.preview_split()

    def select_output_folder(self):
        """Select output folder for split files"""
        folder_path = filedialog.askdirectory(title="Select Output Folder")
        if folder_path:
            self.output_folder_var.set(folder_path)
            self.update_splitter_status(f"Output folder: {folder_path}")

    def select_add_top_file(self):
        """Select CSV/TXT file for adding emails to top of each split file"""
        file_path = filedialog.askopenfilename(
            title="Select CSV/TXT File for Top Emails",
            filetypes=[("CSV files", "*.csv"), ("Text files", "*.txt"), ("All files", "*.*")]
        )
        if file_path:
            self.add_top_file_path.set(file_path)
            self.update_splitter_status(f"Top emails file: {os.path.basename(file_path)}")

    def select_add_bottom_file(self):
        """Select CSV/TXT file for adding emails to bottom of each split file"""
        file_path = filedialog.askopenfilename(
            title="Select CSV/TXT File for Bottom Emails",
            filetypes=[("CSV files", "*.csv"), ("Text files", "*.txt"), ("All files", "*.*")]
        )
        if file_path:
            self.add_bottom_file_path.set(file_path)
            self.update_splitter_status(f"Bottom emails file: {os.path.basename(file_path)}")

    def select_add_after_file(self):
        """Select CSV/TXT file for adding emails after every X emails"""
        file_path = filedialog.askopenfilename(
            title="Select CSV/TXT File for Interval Emails",
            filetypes=[("CSV files", "*.csv"), ("Text files", "*.txt"), ("All files", "*.*")]
        )
        if file_path:
            self.add_after_file_path.set(file_path)
            self.update_splitter_status(f"Interval emails file: {os.path.basename(file_path)}")

    def update_splitter_status(self, message):
        """Update the splitter status text area"""
        self.splitter_status_text.config(state='normal')
        self.splitter_status_text.insert('end', f"{message}\n")
        self.splitter_status_text.see('end')
        self.splitter_status_text.config(state='disabled')

    def clear_splitter_status(self):
        """Clear the splitter status text area"""
        self.splitter_status_text.config(state='normal')
        self.splitter_status_text.delete('1.0', 'end')
        self.splitter_status_text.insert('1.0', "Ready to split data. Select a file and configure split settings.\n")
        self.splitter_status_text.config(state='disabled')

    def preview_split(self):
        """Preview how the data will be split"""
        file_path = self.splitter_file_path.get()
        if not file_path:
            self.update_splitter_status("❌ No file selected!")
            return
        
        split_size = self.split_size_var.get()
        if split_size <= 0:
            self.update_splitter_status("❌ Split size must be greater than 0!")
            return
        
        try:
            # Read the file
            emails = self.read_emails_from_file(file_path)
            if not emails:
                self.update_splitter_status("❌ No valid emails found in file!")
                return
            
            total_emails = len(emails)
            num_files = (total_emails + split_size - 1) // split_size  # Ceiling division
            
            self.update_splitter_status("=" * 50)
            self.update_splitter_status("📊 SPLIT PREVIEW:")
            self.update_splitter_status(f"📁 File: {os.path.basename(file_path)}")
            self.update_splitter_status(f"📧 Total emails: {total_emails:,}")
            self.update_splitter_status(f"✂️ Split size: {split_size:,} emails per file")
            self.update_splitter_status(f"📄 Number of files: {num_files}")
            self.update_splitter_status(f"📂 Output folder: {self.output_folder_var.get()}")
            self.update_splitter_status(f"🏷️ File prefix: {self.file_prefix_var.get()}")
            self.update_splitter_status("=" * 50)
            
            # Show first few files preview
            self.update_splitter_status("📋 File preview:")
            for i in range(min(5, num_files)):
                start_idx = i * split_size
                end_idx = min((i + 1) * split_size, total_emails)
                file_name = f"{self.file_prefix_var.get()}_{i+1:03d}.txt"
                self.update_splitter_status(f"  {file_name}: emails {start_idx+1:,} to {end_idx:,}")
            
            if num_files > 5:
                self.update_splitter_status(f"  ... and {num_files - 5} more files")
            
            self.update_splitter_status("✅ Preview complete. Ready to split!")
            
        except Exception as e:
            self.update_splitter_status(f"❌ Error during preview: {str(e)}")

    def split_data(self):
        """Split the data into multiple files"""
        file_path = self.splitter_file_path.get()
        if not file_path:
            self.update_splitter_status("❌ No file selected!")
            return
        
        split_size = self.split_size_var.get()
        if split_size <= 0:
            self.update_splitter_status("❌ Split size must be greater than 0!")
            return
        
        output_folder = self.output_folder_var.get()
        if not output_folder:
            self.update_splitter_status("❌ No output folder selected!")
            return
        
        try:
            # Create output folder if it doesn't exist
            if not os.path.exists(output_folder):
                os.makedirs(output_folder)
                self.update_splitter_status(f"📁 Created output folder: {output_folder}")
            
            # Read emails from file
            self.update_splitter_status("📖 Reading emails from file...")
            emails = self.read_emails_from_file(file_path)
            if not emails:
                self.update_splitter_status("❌ No valid emails found in file!")
                return
            
            total_emails = len(emails)
            num_files = (total_emails + split_size - 1) // split_size
            
            self.update_splitter_status(f"✂️ Starting split: {total_emails:,} emails into {num_files} files...")
            
            # Split and save files
            files_created = 0
            for i in range(num_files):
                start_idx = i * split_size
                end_idx = min((i + 1) * split_size, total_emails)
                
                # Get chunk of emails
                chunk = emails[start_idx:end_idx]
                
                # Add test emails if configured
                final_chunk = []
                
                # Add top emails from file if specified
                add_top_file = self.add_top_file_path.get().strip()
                if add_top_file and os.path.exists(add_top_file):
                    try:
                        top_emails = self.read_emails_from_file(add_top_file)
                        final_chunk.extend(top_emails)
                        self.update_splitter_status(f"📤 Added {len(top_emails)} top emails from {os.path.basename(add_top_file)}")
                    except Exception as e:
                        self.update_splitter_status(f"⚠️ Error loading top emails: {str(e)}")
                
                # Add single top email if specified (legacy option)
                top_email = self.top_email_var.get().strip()
                if top_email:
                    final_chunk.append(top_email)
                
                # Add regular emails with test emails and interval emails
                test_interval = self.test_email_interval_var.get()
                add_after_interval = self.add_after_interval_var.get()
                add_after_file = self.add_after_file_path.get().strip()
                add_after_emails = []
                
                # Load interval emails if specified
                if add_after_file and os.path.exists(add_after_file):
                    try:
                        add_after_emails = self.read_emails_from_file(add_after_file)
                        self.update_splitter_status(f"📤 Loaded {len(add_after_emails)} interval emails from {os.path.basename(add_after_file)}")
                    except Exception as e:
                        self.update_splitter_status(f"⚠️ Error loading interval emails: {str(e)}")
                
                for j, email in enumerate(chunk):
                    final_chunk.append(email)
                    
                    # Add test email at intervals (if interval > 0)
                    if test_interval > 0 and (j + 1) % test_interval == 0:
                        test_email = f"test{j+1}@example.com"  # You can customize this
                        final_chunk.append(test_email)
                    
                    # Add interval emails after every X emails
                    if add_after_interval > 0 and add_after_emails and (j + 1) % add_after_interval == 0:
                        final_chunk.extend(add_after_emails)
                        self.update_splitter_status(f"📤 Added {len(add_after_emails)} interval emails after email {j+1}")
                
                # Add single bottom email if specified (legacy option)
                bottom_email = self.bottom_email_var.get().strip()
                if bottom_email:
                    final_chunk.append(bottom_email)
                
                # Add bottom emails from file if specified
                add_bottom_file = self.add_bottom_file_path.get().strip()
                if add_bottom_file and os.path.exists(add_bottom_file):
                    try:
                        bottom_emails = self.read_emails_from_file(add_bottom_file)
                        final_chunk.extend(bottom_emails)
                        self.update_splitter_status(f"📤 Added {len(bottom_emails)} bottom emails from {os.path.basename(add_bottom_file)}")
                    except Exception as e:
                        self.update_splitter_status(f"⚠️ Error loading bottom emails: {str(e)}")
                
                # Create filename
                file_name = f"{self.file_prefix_var.get()}_{i+1:03d}.txt"
                file_path_out = os.path.join(output_folder, file_name)
                
                # Save chunk to file
                with open(file_path_out, 'w', encoding='utf-8') as f:
                    for email in final_chunk:
                        f.write(f"{email}\n")
                
                files_created += 1
                self.update_splitter_status(f"✅ Created: {file_name} ({len(chunk):,} emails)")
            
            # Show summary
            self.update_splitter_status("=" * 50)
            self.update_splitter_status("🎉 SPLIT COMPLETE!")
            self.update_splitter_status(f"📁 Output folder: {output_folder}")
            self.update_splitter_status(f"📄 Files created: {files_created}")
            self.update_splitter_status(f"📧 Total emails processed: {total_emails:,}")
            self.update_splitter_status(f"✂️ Split size used: {split_size:,} emails per file")
            self.update_splitter_status("=" * 50)
            
            # Show success message
            messagebox.showinfo(
                "Split Complete",
                f"Successfully split {total_emails:,} emails into {files_created} files!\n\n"
                f"Output folder: {output_folder}"
            )
            
        except Exception as e:
            self.update_splitter_status(f"❌ Error during split: {str(e)}")
            messagebox.showerror("Split Error", f"Failed to split data: {str(e)}")

    def read_emails_from_file(self, file_path):
        """Read emails from CSV or TXT file"""
        emails = []
        try:
            if file_path.lower().endswith('.csv'):
                # Read CSV file
                df = pd.read_csv(file_path)
                if len(df.columns) == 1:
                    # Single column - assume it's emails
                    emails = df.iloc[:, 0].dropna().astype(str).tolist()
                else:
                    # Multiple columns - look for email column
                    email_col = None
                    for col in df.columns:
                        if 'email' in col.lower():
                            email_col = col
                            break
                    
                    if email_col:
                        emails = df[email_col].dropna().astype(str).tolist()
                    else:
                        # Use first column
                        emails = df.iloc[:, 0].dropna().astype(str).tolist()
            else:
                # Read TXT file
                with open(file_path, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                    emails = [line.strip() for line in lines if line.strip()]
            
            # Filter valid emails
            valid_emails = []
            for email in emails:
                if '@' in email and '.' in email.split('@')[1]:
                    valid_emails.append(email)
            
            return valid_emails
            
        except Exception as e:
            self.update_splitter_status(f"❌ Error reading file: {str(e)}")
            return []

    def load_top_email_from_file(self):
        """Load top email from a text file"""
        try:
            file_path = filedialog.askopenfilename(
                title="Select Top Email File",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
            )
            if file_path:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                    self.top_email_var.set(content)
                    self.update_splitter_status(f"✅ Top email loaded from: {os.path.basename(file_path)}")
        except Exception as e:
            self.update_splitter_status(f"❌ Error loading top email: {str(e)}")

    def load_bottom_email_from_file(self):
        """Load bottom email from a text file"""
        try:
            file_path = filedialog.askopenfilename(
                title="Select Bottom Email File",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
            )
            if file_path:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                    self.bottom_email_var.set(content)
                    self.update_splitter_status(f"✅ Bottom email loaded from: {os.path.basename(file_path)}")
        except Exception as e:
            self.update_splitter_status(f"❌ Error loading bottom email: {str(e)}")

    def clear_splitter(self):
        """Clear all splitter fields"""
        self.splitter_file_path.set("")
        self.split_size_var.set(300)
        self.file_prefix_var.set("email_list")
        # Keep output folder as desktop
        desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
        self.output_folder_var.set(desktop_path)
        # Clear test email fields
        self.top_email_var.set("")
        self.bottom_email_var.set("")
        self.test_email_interval_var.set(50)
        # Clear additional email options
        self.add_top_file_path.set("")
        self.add_bottom_file_path.set("")
        self.add_after_file_path.set("")
        self.add_after_interval_var.set(50)
        self.clear_splitter_status()

    def run(self):
        """Start the GUI application"""
        # Add logout functionality
        self.setup_logout_functionality()
        self.root.mainloop()
    
    def setup_logout_functionality(self):
        """Setup logout functionality"""
        def on_logout():
            result = messagebox.askyesno("Logout", "Are you sure you want to logout?\n\nThis will close the application.")
            if result:
                self.log_message("Logging out...")
                # Clear sensitive data
                if hasattr(self, 'smtp_password'):
                    self.smtp_password.set('')
                if hasattr(self, 'smtp_username'):
                    self.smtp_username.set('')
                    
                # Clear session data
                self.aws_connected = False
                self.aws_user_data = None
                
                self.log_message("Logged out successfully. Credentials cleared.")
                
                # Force close all windows
                try:
                    self.root.destroy()
                except:
                    pass
                
                # Force exit
                os._exit(0)
        
        def on_session_timeout():
            messagebox.showwarning("Session Expired", "Your session has expired due to inactivity.\n\nPlease login again.")
            print("[Logout] Session timeout - closing application")
            self.aws_connected = False
            self.aws_user_data = None
            
            # Force close all windows
            try:
                self.root.destroy()
            except:
                pass
            
            # Force exit
            os._exit(1)
        
        # Add logout button to menu or toolbar
        try:
            # Create logout button in top menu
            logout_frame = tk.Frame(self.root, bg='#2b2b2b')
            logout_frame.pack(side='top', fill='x', padx=5, pady=2)
            
            # Add user info
            if hasattr(self, 'aws_user_data') and self.aws_user_data:
                user_info = tk.Label(logout_frame, 
                                   text=f"👤 {self.aws_user_data.get('username', 'User')}", 
                                   font=('Arial', 10, 'bold'),
                                   fg='#00ff88', bg='#2b2b2b')
                user_info.pack(side='left', padx=5)
            
            # Session timeout label
            timeout_label = tk.Label(logout_frame, 
                                   text="⏰ Session Active", 
                                   font=('Arial', 9),
                                   fg='#00ff88', bg='#2b2b2b')
            timeout_label.pack(side='left', padx=20)
            
            logout_btn = tk.Button(logout_frame, text="🚪 LOGOUT", 
                                  command=on_logout,
                                  font=('Arial', 10, 'bold'),
                                  bg='#ff4444', fg='#ffffff',
                                  relief='raised', bd=1)
            logout_btn.pack(side='right', padx=5)
            
            # Auto logout disabled - session will remain active until user logs out manually
            # def check_inactivity():
            #     try:
            #         # You can implement more sophisticated inactivity detection here
            #         # For now, just schedule auto-logout after 30 minutes
            #         self.root.after(30 * 60 * 1000, on_session_timeout)  # 30 minutes
            #     except Exception as e:
            #         print(f"[Logout] Error in inactivity check: {e}")
            
            # # Start inactivity check
            # self.root.after(1000, check_inactivity)
            
        except Exception as e:
            print(f"[Logout] Error setting up logout: {e}")
    
    def check_session_timeout(self):
        """Check if session has timed out"""
        # You can implement session timeout logic here
        # For now, just check if user is still connected
        if not hasattr(self, 'aws_connected') or not self.aws_connected:
            messagebox.showwarning("Session Expired", "Your session has expired. Please login again.")
            self.root.quit()
            sys.exit(1)

    # ==================== PREVIEW WINDOW ====================
    def open_preview_window(self):
        try:
            preview_win = tk.Toplevel(self.root)
            preview_win.title("Code and Preview")
            preview_win.geometry("1000x600")

            # Split view
            paned = tk.PanedWindow(preview_win, orient=tk.HORIZONTAL)
            paned.pack(fill='both', expand=True)

            # Left: Code editor
            code_frame = tk.Frame(paned)
            code_text = tk.Text(code_frame, wrap='none')
            code_text.pack(side='left', fill='both', expand=True)

            # Scrollbars
            yscroll = ttk.Scrollbar(code_frame, orient='vertical', command=code_text.yview)
            yscroll.pack(side='right', fill='y')
            code_text.config(yscrollcommand=yscroll.set)

            xscroll = ttk.Scrollbar(code_frame, orient='horizontal', command=code_text.xview)
            xscroll.pack(side='bottom', fill='x')
            code_text.config(xscrollcommand=xscroll.set)

            # Seed with current content
            code_text.insert("1.0", self.html_text.get('1.0', 'end'))
            paned.add(code_frame, minsize=280)

            # Right: HTML preview
            preview_frame = tk.Frame(paned)
            if HtmlFrame is not None:
                preview_widget = HtmlFrame(preview_frame)
                preview_widget.pack(fill='both', expand=True, padx=16, pady=12)
                preview_widget.load_html(code_text.get("1.0", "end"))
            elif HTMLLabel is not None:
                # Basic renderer without CSS
                preview_widget = HTMLLabel(preview_frame, html=code_text.get("1.0", "end"))
                preview_widget.pack(fill='both', expand=True, padx=16, pady=12)
            else:
                fallback = tk.Label(preview_frame, text="Install 'tkinterweb' or 'tkhtmlview' for HTML preview", fg='red')
                fallback.pack(padx=16, pady=12)
                preview_widget = None
            paned.add(preview_frame)

            # Keep preview wider by default
            preview_win.update_idletasks()
            try:
                total_w = paned.winfo_width() or preview_win.winfo_width()
                paned.sash_place(0, int(total_w * 0.42), 1)
            except Exception:
                pass

            # Sync on code change
            def on_code_change(event=None):
                if code_text.edit_modified():
                    new_html = code_text.get("1.0", "end")
                    # Update preview
                    try:
                        if HtmlFrame is not None and preview_widget is not None and hasattr(preview_widget, 'load_html'):
                            preview_widget.load_html(new_html)
                        elif HTMLLabel is not None and preview_widget is not None:
                            preview_widget.set_html(new_html)
                    except Exception:
                        pass
                    code_text.edit_modified(False)

                    # Sync to main editor
                    try:
                        self.html_text.delete('1.0', 'end')
                        self.html_text.insert('1.0', new_html)
                    except Exception:
                        pass

            code_text.bind("<<Modified>>", on_code_change)
        except Exception as e:
            messagebox.showerror("Preview Error", f"Failed to open preview: {str(e)}")

    def show_user_management(self):
        """Show user management interface for AWS panel"""
        if not hasattr(self, 'aws_connection') or not self.aws_connection.is_connected:
            messagebox.showerror("Error", "Please login to AWS panel first!")
            return
        
        # Create user management window
        user_win = tk.Toplevel(self.root)
        user_win.title("AWS Panel - User Management")
        user_win.resizable(True, True)
        user_win.configure(bg='#ffffff')
        user_win.transient(self.root)
        user_win.grab_set()
        
        # Set window size
        w, h = 800, 600
        sw = user_win.winfo_screenwidth()
        sh = user_win.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 2
        user_win.geometry(f"{w}x{h}+{x}+{y}")
        
        # Main frame
        main_frame = tk.Frame(user_win, bg='#ffffff')
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Title
        title_label = tk.Label(
            main_frame, 
            text="AWS Panel User Management", 
            font=('Segoe UI', 18, 'bold'),
            fg='#007bff',
            bg='#ffffff'
        )
        title_label.pack(pady=(0, 20))
        
        # Create user section
        create_frame = tk.LabelFrame(main_frame, text="Create New User", font=('Segoe UI', 12, 'bold'), 
                                   fg='#007bff', bg='#ffffff', bd=2, relief='groove')
        create_frame.pack(fill='x', pady=(0, 20))
        
        # Username field
        tk.Label(create_frame, text="Username:", fg='#333333', bg='#ffffff', font=('Segoe UI', 10)).pack(anchor='w', padx=20, pady=(20, 5))
        username_var = tk.StringVar()
        username_entry = tk.Entry(create_frame, textvariable=username_var, font=('Segoe UI', 10), 
                                bg='#ffffff', fg='#333333', relief='solid', bd=1)
        username_entry.pack(fill='x', padx=20, pady=(0, 15))
        
        # Password field
        tk.Label(create_frame, text="Password:", fg='#333333', bg='#ffffff', font=('Segoe UI', 10)).pack(anchor='w', padx=20, pady=(0, 5))
        password_var = tk.StringVar()
        password_entry = tk.Entry(create_frame, textvariable=password_var, show='*', font=('Segoe UI', 10), 
                                bg='#ffffff', fg='#333333', relief='solid', bd=1)
        password_entry.pack(fill='x', padx=20, pady=(0, 15))
        
        # Email field
        tk.Label(create_frame, text="Email (optional):", fg='#333333', bg='#ffffff', font=('Segoe UI', 10)).pack(anchor='w', padx=20, pady=(0, 5))
        email_var = tk.StringVar()
        email_entry = tk.Entry(create_frame, textvariable=email_var, font=('Segoe UI', 10), 
                             bg='#ffffff', fg='#333333', relief='solid', bd=1)
        email_entry.pack(fill='x', padx=20, pady=(0, 20))
        
        # Create button
        create_btn = tk.Button(create_frame, text="Create User", font=('Segoe UI', 10, 'bold'),
                             bg='#28a745', fg='white', relief='flat', bd=0, padx=20, pady=8)
        create_btn.pack(pady=(0, 20))
        
        # Users list section
        list_frame = tk.LabelFrame(main_frame, text="Existing Users", font=('Segoe UI', 12, 'bold'), 
                                 fg='#007bff', bg='#ffffff', bd=2, relief='groove')
        list_frame.pack(fill='both', expand=True)
        
        # Users listbox with scrollbar
        listbox_frame = tk.Frame(list_frame, bg='#ffffff')
        listbox_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        users_listbox = tk.Listbox(listbox_frame, font=('Segoe UI', 10), bg='#ffffff', fg='#333333', 
                                 relief='solid', bd=1, selectmode='single')
        users_listbox.pack(side='left', fill='both', expand=True)
        
        scrollbar = tk.Scrollbar(listbox_frame, orient='vertical', command=users_listbox.yview)
        scrollbar.pack(side='right', fill='y')
        users_listbox.config(yscrollcommand=scrollbar.set)
        
        # Buttons frame
        buttons_frame = tk.Frame(list_frame, bg='#ffffff')
        buttons_frame.pack(fill='x', padx=20, pady=(0, 20))
        
        # Refresh button
        refresh_btn = tk.Button(buttons_frame, text="🔄 Refresh Users", font=('Segoe UI', 10),
                              bg='#007bff', fg='white', relief='flat', bd=0, padx=15, pady=8)
        refresh_btn.pack(side='left', padx=(0, 10))
        
        # Delete button
        delete_btn = tk.Button(buttons_frame, text="🗑️ Delete Selected", font=('Segoe UI', 10),
                             bg='#dc3545', fg='white', relief='flat', bd=0, padx=15, pady=8)
        delete_btn.pack(side='left')
        
        # Status label
        status_label = tk.Label(main_frame, text="", fg='#007bff', bg='#ffffff', font=('Segoe UI', 9))
        status_label.pack(pady=(10, 0))
        
        # Functions
        def refresh_users():
            """Refresh the users list"""
            try:
                success, result = self.aws_connection.get_users()
                if success:
                    users_listbox.delete(0, tk.END)
                    if isinstance(result, list) and result:
                        for user in result:
                            users_listbox.insert(tk.END, user)
                        status_label.config(text=f"✅ Found {len(result)} users", fg='#28a745')
                    else:
                        users_listbox.insert(tk.END, "No users found")
                        status_label.config(text="ℹ️ No users found", fg='#007bff')
                else:
                    status_label.config(text=f"❌ Error: {result}", fg='#dc3545')
            except Exception as e:
                status_label.config(text=f"❌ Error: {str(e)}", fg='#dc3545')
        
        def create_user():
            """Create a new user"""
            username = username_var.get().strip()
            password = password_var.get()
            email = email_var.get().strip()
            
            if not username or not password:
                status_label.config(text="❌ Please enter username and password", fg='#dc3545')
                return
            
            try:
                success, message = self.aws_connection.create_user(username, password, email)
                if success:
                    status_label.config(text=f"✅ {message}", fg='#28a745')
                    # Clear fields
                    username_var.set("")
                    password_var.set("")
                    email_var.set("")
                    # Refresh users list
                    refresh_users()
                else:
                    status_label.config(text=f"❌ {message}", fg='#dc3545')
            except Exception as e:
                status_label.config(text=f"❌ Error: {str(e)}", fg='#dc3545')
        
        def delete_user():
            """Delete selected user"""
            selection = users_listbox.curselection()
            if not selection:
                status_label.config(text="❌ Please select a user to delete", fg='#dc3545')
                return
            
            username = users_listbox.get(selection[0])
            if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete user '{username}'?"):
                try:
                    success, message = self.aws_connection.delete_user(username)
                    if success:
                        status_label.config(text=f"✅ {message}", fg='#28a745')
                        refresh_users()
                    else:
                        status_label.config(text=f"❌ {message}", fg='#dc3545')
                except Exception as e:
                    status_label.config(text=f"❌ Error: {str(e)}", fg='#dc3545')
        
        # Bind buttons
        create_btn.config(command=create_user)
        refresh_btn.config(command=refresh_users)
        delete_btn.config(command=delete_user)
        
        # Initial load
        refresh_users()
        
        # Focus on username field
        username_entry.focus()

if __name__ == "__main__":
    # Create templates directory if it doesn't exist
    if not os.path.exists("templates"):
        os.makedirs("templates")
        print("Created templates directory")
    
    app = AIMailerPro()
    
    # Show simple popup login before starting the app
    app._pre_gui_login()
    
    app.run()
    