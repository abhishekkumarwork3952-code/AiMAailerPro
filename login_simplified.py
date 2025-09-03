import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import threading
import time
import sys
import json

# Import our modular components
from aws_connection import AWSConnection
from email_sender import EmailSender
from ui_components import UIComponents
from templates import EmailTemplates
from utils import Utils
from splitter import DataSplitter

class AIMailerPro:
    """Main application class"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("AI Mailer Pro")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f0f0f0')
        
        # Initialize components
        self.aws_connection = AWSConnection()
        self.email_sender = EmailSender()
        self.ui = UIComponents()
        self.templates = EmailTemplates()
        
        # Application state
        self.is_logged_in = False
        self.smtp_configs = []
        self.email_list = []
        self.current_template = ""
        self.current_subject = ""
        
        # Setup UI
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the main UI"""
        # Create main container
        main_container = self.ui.create_frame(self.root)
        main_container.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Create notebook for tabs
        self.notebook = self.ui.create_notebook(main_container)
        self.notebook.pack(fill='both', expand=True)
        
        # Setup tabs
        self.setup_login_tab()
        self.setup_smtp_tab()
        self.setup_emails_tab()
        self.setup_templates_tab()
        self.setup_send_tab()
        self.setup_splitter_tab()  # Add splitter tab
        
        # Status bar
        self.status_frame, self.status_label = self.ui.create_status_bar(self.root)
        self.status_frame.pack(side='bottom', fill='x')
        
    def setup_login_tab(self):
        """Setup login tab"""
        login_frame = self.ui.create_frame(self.notebook)
        self.notebook.add(login_frame, text="🔐 Login")
        
        # Title
        title_label = self.ui.create_styled_label(
            login_frame, 
            text="AI Mailer Pro - Login", 
            font=('Segoe UI', 24, 'bold')
        )
        title_label.pack(pady=20)
        
        # Login form
        form_frame = self.ui.create_frame(login_frame)
        form_frame.pack(pady=20)
        
        # Username
        username_label = self.ui.create_styled_label(form_frame, text="Username:", font=('Segoe UI', 12))
        username_label.pack(pady=5)
        self.username_entry = self.ui.create_styled_entry(form_frame, font=('Segoe UI', 12), width=30)
        self.username_entry.pack(pady=5)
        
        # Password
        password_label = self.ui.create_styled_label(form_frame, text="Password:", font=('Segoe UI', 12))
        password_label.pack(pady=5)
        self.password_entry = self.ui.create_styled_entry(form_frame, font=('Segoe UI', 12), width=30, show='*')
        self.password_entry.pack(pady=5)
        
        # Login button
        login_button = self.ui.create_styled_button(
            form_frame, 
            text="Login", 
            command=self.login
        )
        login_button.pack(pady=20)
        
        # Status
        self.login_status_label = self.ui.create_styled_label(form_frame, text="", font=('Segoe UI', 10))
        self.login_status_label.pack(pady=10)
        
    def setup_smtp_tab(self):
        """Setup SMTP configuration tab"""
        smtp_frame = self.ui.create_frame(self.notebook)
        self.notebook.add(smtp_frame, text="📧 SMTP Config")
        
        # Title
        title_label = self.ui.create_styled_label(
            smtp_frame, 
            text="SMTP Configuration", 
            font=('Segoe UI', 20, 'bold')
        )
        title_label.pack(pady=20)
        
        # SMTP configurations list
        self.smtp_tree = self.ui.create_treeview(smtp_frame, columns=('Server', 'Username', 'Status', 'Remaining'))
        self.ui.setup_treeview_columns(self.smtp_tree, ['Server', 'Username', 'Status', 'Remaining'])
        self.smtp_tree.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Buttons
        button_frame = self.ui.create_frame(smtp_frame)
        button_frame.pack(pady=10)
        
        refresh_button = self.ui.create_styled_button(button_frame, text="🔄 Refresh", command=self.refresh_smtp_status)
        refresh_button.pack(side='left', padx=5)
        
        test_button = self.ui.create_styled_button(button_frame, text="🧪 Test Connection", command=self.test_smtp)
        test_button.pack(side='left', padx=5)
        
    def setup_emails_tab(self):
        """Setup emails tab"""
        emails_frame = self.ui.create_frame(self.notebook)
        self.notebook.add(emails_frame, text="📋 Emails")
        
        # Title
        title_label = self.ui.create_styled_label(
            emails_frame, 
            text="Email Management", 
            font=('Segoe UI', 20, 'bold')
        )
        title_label.pack(pady=20)
        
        # Email list
        self.email_tree = self.ui.create_treeview(emails_frame, columns=('Email', 'Status'))
        self.ui.setup_treeview_columns(self.email_tree, ['Email', 'Status'])
        self.email_tree.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Buttons
        button_frame = self.ui.create_frame(emails_frame)
        button_frame.pack(pady=10)
        
        load_button = self.ui.create_styled_button(button_frame, text="📁 Load Emails", command=self.load_emails)
        load_button.pack(side='left', padx=5)
        
        clear_button = self.ui.create_styled_button(button_frame, text="🗑️ Clear", command=self.clear_emails)
        clear_button.pack(side='left', padx=5)
        
        # Status
        self.email_status_label = self.ui.create_styled_label(emails_frame, text="No emails loaded", font=('Segoe UI', 10))
        self.email_status_label.pack(pady=10)
        
    def setup_templates_tab(self):
        """Setup templates tab"""
        templates_frame = self.ui.create_frame(self.notebook)
        self.notebook.add(templates_frame, text="📝 Templates")
        
        # Title
        title_label = self.ui.create_styled_label(
            templates_frame, 
            text="Email Templates", 
            font=('Segoe UI', 20, 'bold')
        )
        title_label.pack(pady=20)
        
        # Template selection
        template_frame = self.ui.create_frame(templates_frame)
        template_frame.pack(fill='x', padx=20, pady=10)
        
        template_label = self.ui.create_styled_label(template_frame, text="Select Template:", font=('Segoe UI', 12))
        template_label.pack(side='left', padx=5)
        
        self.template_var = tk.StringVar()
        template_combo = ttk.Combobox(
            template_frame, 
            textvariable=self.template_var,
            values=self.templates.get_all_templates(),
            state='readonly',
            font=('Segoe UI', 12)
        )
        template_combo.pack(side='left', padx=5)
        template_combo.bind('<<ComboboxSelected>>', self.on_template_selected)
        
        # Subject
        subject_frame = self.ui.create_frame(templates_frame)
        subject_frame.pack(fill='x', padx=20, pady=10)
        
        subject_label = self.ui.create_styled_label(subject_frame, text="Subject:", font=('Segoe UI', 12))
        subject_label.pack(side='left', padx=5)
        
        self.subject_entry = self.ui.create_styled_entry(subject_frame, font=('Segoe UI', 12), width=40)
        self.subject_entry.pack(side='left', padx=5)
        
        # HTML content
        content_frame = self.ui.create_frame(templates_frame)
        content_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        content_label = self.ui.create_styled_label(content_frame, text="HTML Content:", font=('Segoe UI', 12))
        content_label.pack(anchor='w')
        
        self.html_text = self.ui.create_styled_text(content_frame, height=20, font=('Consolas', 10))
        self.html_text.pack(fill='both', expand=True, pady=5)
        
        # Buttons
        button_frame = self.ui.create_frame(templates_frame)
        button_frame.pack(pady=10)
        
        preview_button = self.ui.create_styled_button(button_frame, text="👁️ Preview", command=self.preview_template)
        preview_button.pack(side='left', padx=5)
        
        tags_button = self.ui.create_styled_button(button_frame, text="🏷️ Tags", command=self.show_tags_help)
        tags_button.pack(side='left', padx=5)
        
    def setup_send_tab(self):
        """Setup send tab"""
        send_frame = self.ui.create_frame(self.notebook)
        self.notebook.add(send_frame, text="📤 Send")
        
        # Title
        title_label = self.ui.create_styled_label(
            send_frame, 
            text="Send Emails", 
            font=('Segoe UI', 20, 'bold')
        )
        title_label.pack(pady=20)
        
        # Settings frame
        settings_frame = self.ui.create_frame(send_frame)
        settings_frame.pack(fill='x', padx=20, pady=10)
        
        # Attachment type
        attachment_frame = self.ui.create_frame(settings_frame)
        attachment_frame.pack(fill='x', pady=5)
        
        attachment_label = self.ui.create_styled_label(attachment_frame, text="Attachment Type:", font=('Segoe UI', 12))
        attachment_label.pack(side='left', padx=5)
        
        self.attachment_var = tk.StringVar(value="pdf")
        pdf_radio = ttk.Radiobutton(attachment_frame, text="PDF", variable=self.attachment_var, value="pdf")
        pdf_radio.pack(side='left', padx=5)
        image_radio = ttk.Radiobutton(attachment_frame, text="Image", variable=self.attachment_var, value="image")
        image_radio.pack(side='left', padx=5)
        
        # Progress
        progress_frame = self.ui.create_frame(send_frame)
        progress_frame.pack(fill='x', padx=20, pady=10)
        
        self.progress_bar = self.ui.create_progress_bar(progress_frame, length=400)
        self.progress_bar.pack(pady=5)
        
        self.progress_label = self.ui.create_styled_label(progress_frame, text="Ready to send", font=('Segoe UI', 10))
        self.progress_label.pack(pady=5)
        
        # Send button
        self.send_button = self.ui.create_styled_button(
            send_frame, 
            text="📤 Send Emails", 
            command=self.send_emails
        )
        self.send_button.pack(pady=20)
        
        # Results
        results_frame = self.ui.create_frame(send_frame)
        results_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        results_label = self.ui.create_styled_label(results_frame, text="Results:", font=('Segoe UI', 12))
        results_label.pack(anchor='w')
        
        self.results_text = self.ui.create_styled_text(results_frame, height=10, font=('Consolas', 9))
        self.results_text.pack(fill='both', expand=True, pady=5)
        
    def setup_splitter_tab(self):
        """Setup data splitter tab"""
        splitter_frame = self.ui.create_frame(self.notebook)
        self.notebook.add(splitter_frame, text="✂️ Data Splitter")
        
        # Create scrollable frame for splitter
        canvas = tk.Canvas(splitter_frame, bg='white', highlightthickness=0)
        scrollbar = ttk.Scrollbar(splitter_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = self.ui.create_frame(canvas)
        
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
        
        # Initialize splitter
        self.data_splitter = DataSplitter(scrollable_frame, self.ui)
        self.data_splitter.get_widget().pack(fill='both', expand=True, padx=20, pady=20)
        
    def login(self):
        """Handle login"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not username or not password:
            self.ui.show_message("Error", "Please enter username and password", "error")
            return
        
        # Show loading
        self.login_status_label.config(text="Logging in...", foreground='blue')
        self.root.update()
        
        # Login in thread
        def login_thread():
            success, message = self.aws_connection.login(username, password)
            
            def update_ui():
                if success:
                    self.is_logged_in = True
                    self.login_status_label.config(text="Login successful!", foreground='green')
                    self.load_smtp_configs()
                    self.ui.show_message("Success", "Login successful!", "success")
                else:
                    self.login_status_label.config(text=f"Login failed: {message}", foreground='red')
                    self.ui.show_message("Error", f"Login failed: {message}", "error")
            
            self.root.after(0, update_ui)
        
        threading.Thread(target=login_thread, daemon=True).start()
        
    def load_smtp_configs(self):
        """Load SMTP configurations"""
        if not self.is_logged_in:
            return
        
        configs = self.aws_connection.get_smtp_configs()
        if configs:
            self.smtp_configs = configs
            self.email_sender.load_smtp_configs(configs)
            self.refresh_smtp_status()
        
    def refresh_smtp_status(self):
        """Refresh SMTP status"""
        # Clear existing items
        for item in self.smtp_tree.get_children():
            self.smtp_tree.delete(item)
        
        # Add SMTP configurations
        for i, config in enumerate(self.smtp_configs):
            if config.get('enabled', True):
                status = "Active" if config.get('enabled', True) else "Disabled"
                remaining = config.get('daily_limit', 500) - config.get('sent_today', 0)
                
                self.smtp_tree.insert('', 'end', values=(
                    config.get('server', 'Unknown'),
                    config.get('username', 'Unknown'),
                    status,
                    f"{remaining}/{config.get('daily_limit', 500)}"
                ))
        
    def test_smtp(self):
        """Test SMTP connection"""
        selection = self.smtp_tree.selection()
        if not selection:
            self.ui.show_message("Error", "Please select an SMTP configuration", "error")
            return
        
        # Get selected index
        item = self.smtp_tree.item(selection[0])
        server = item['values'][0]
        
        # Find config index
        config_index = None
        for i, config in enumerate(self.smtp_configs):
            if config.get('server') == server:
                config_index = i
                break
        
        if config_index is None:
            self.ui.show_message("Error", "SMTP configuration not found", "error")
            return
        
        # Test connection
        success, message = self.email_sender.test_smtp_connection(config_index)
        if success:
            self.ui.show_message("Success", "SMTP connection successful!", "success")
        else:
            self.ui.show_message("Error", f"SMTP connection failed: {message}", "error")
        
    def load_emails(self):
        """Load emails from file"""
        file_path = self.ui.show_file_dialog(
            "Select Email File",
            [("CSV files", "*.csv"), ("Excel files", "*.xlsx *.xls"), ("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if file_path:
            emails, message = Utils.load_emails_from_file(file_path)
            if emails:
                self.email_list = emails
                self.update_email_list()
                self.email_status_label.config(text=message, foreground='green')
            else:
                self.ui.show_message("Error", message, "error")
        
    def clear_emails(self):
        """Clear email list"""
        self.email_list = []
        self.update_email_list()
        self.email_status_label.config(text="No emails loaded", foreground='black')
        
    def update_email_list(self):
        """Update email list display"""
        # Clear existing items
        for item in self.email_tree.get_children():
            self.email_tree.delete(item)
        
        # Add emails
        for email in self.email_list:
            self.email_tree.insert('', 'end', values=(email, 'Pending'))
        
    def on_template_selected(self, event):
        """Handle template selection"""
        template_name = self.template_var.get()
        if template_name:
            template_content = self.templates.get_template(template_name)
            self.html_text.delete('1.0', tk.END)
            self.html_text.insert('1.0', template_content)
        
    def preview_template(self):
        """Preview template"""
        html_content = self.html_text.get('1.0', tk.END)
        if html_content.strip():
            # Create preview window
            preview_window = tk.Toplevel(self.root)
            preview_window.title("Template Preview")
            preview_window.geometry("800x600")
            
            # Create HTML preview
            preview_widget = self.ui.create_html_preview(preview_window, html_content)
            preview_widget.pack(fill='both', expand=True, padx=10, pady=10)
        else:
            self.ui.show_message("Error", "No HTML content to preview", "error")
        
    def show_tags_help(self):
        """Show tags help"""
        tags_info = Utils.get_available_tags()
        
        # Create help window
        help_window = tk.Toplevel(self.root)
        help_window.title("🏷️ Available Tags")
        help_window.geometry("600x500")
        
        # Create text widget
        text_widget = self.ui.create_styled_text(help_window, font=('Consolas', 10))
        text_widget.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Add tags information
        content = "🏷️ AVAILABLE TAGS IN AI MAILER PRO\n"
        content += "=" * 50 + "\n\n"
        
        for category, tags in tags_info.items():
            content += f"{category}:\n"
            content += "-" * len(category) + "\n"
            for tag, description in tags.items():
                content += f"{tag}: {description}\n"
            content += "\n"
        
        text_widget.insert('1.0', content)
        text_widget.config(state='disabled')
        
    def send_emails(self):
        """Send emails"""
        if not self.email_list:
            self.ui.show_message("Error", "No emails loaded", "error")
            return
        
        if not self.smtp_configs:
            self.ui.show_message("Error", "No SMTP configurations available", "error")
            return
        
        html_content = self.html_text.get('1.0', tk.END).strip()
        if not html_content:
            self.ui.show_message("Error", "No HTML content", "error")
            return
        
        subject = self.subject_entry.get().strip()
        if not subject:
            self.ui.show_message("Error", "Please enter a subject", "error")
            return
        
        attachment_type = self.attachment_var.get()
        
        # Disable send button
        self.send_button.config(state='disabled')
        
        # Clear results
        self.results_text.delete('1.0', tk.END)
        
        # Send emails in thread
        def send_thread():
            results = self.email_sender.send_bulk_emails(
                self.email_list,
                subject,
                html_content,
                attachment_type,
                progress_callback=self.update_progress
            )
            
            def update_ui():
                # Update results
                self.results_text.delete('1.0', tk.END)
                for result in results:
                    status = "✅" if result['success'] else "❌"
                    self.results_text.insert(tk.END, f"{status} {result['email']}: {result['message']}\n")
                
                # Re-enable send button
                self.send_button.config(state='normal')
                
                # Show completion message
                success_count = sum(1 for r in results if r['success'])
                self.ui.show_message(
                    "Complete", 
                    f"Sent {success_count}/{len(results)} emails successfully", 
                    "success" if success_count > 0 else "error"
                )
            
            self.root.after(0, update_ui)
        
        threading.Thread(target=send_thread, daemon=True).start()
        
    def update_progress(self, progress, message):
        """Update progress bar and label"""
        def update_ui():
            self.progress_bar['value'] = progress
            self.progress_label.config(text=message)
            self.root.update()
        
        self.root.after(0, update_ui)
        
    def run(self):
        """Run the application"""
        self.root.mainloop()

if __name__ == "__main__":
    app = AIMailerPro()
    app.run()
