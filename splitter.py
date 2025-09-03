import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import os
import pandas as pd
import threading

class DataSplitter:
    """Data Splitter functionality for splitting large email lists"""
    
    def __init__(self, parent, ui_components):
        self.parent = parent
        self.ui = ui_components
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the data splitter UI"""
        # Create main container
        self.main_container = self.ui.create_frame(self.parent)
        
        # Title
        title_label = self.ui.create_styled_label(
            self.main_container,
            text="📊 DATA SPLITTER - Split Large Email Lists",
            font=('Courier', 14, 'bold')
        )
        title_label.pack(pady=(0, 20))
        
        # File Selection Section
        file_section = ttk.LabelFrame(self.main_container, text="📁 File Selection")
        file_section.pack(fill='x', pady=(0, 10))
        
        file_frame = self.ui.create_frame(file_section)
        file_frame.pack(fill='x', padx=10, pady=10)
        
        file_label = self.ui.create_styled_label(
            file_frame,
            text="SELECT LARGE CSV/TXT FILE:",
            font=('Segoe UI', 10, 'bold')
        )
        file_label.pack(anchor='w', pady=(0, 5))
        
        file_btn_frame = self.ui.create_frame(file_frame)
        file_btn_frame.pack(fill='x')
        
        self.splitter_file_path = tk.StringVar()
        browse_button = self.ui.create_styled_button(
            file_btn_frame,
            text="📁 BROWSE FILE",
            command=self.select_splitter_file
        )
        browse_button.pack(side='left')
        
        self.splitter_file_label = ttk.Label(
            file_btn_frame,
            textvariable=self.splitter_file_path,
            font=('Segoe UI', 9)
        )
        self.splitter_file_label.pack(side='left', padx=(10, 0))
        
        # Split Configuration Section
        config_section = ttk.LabelFrame(self.main_container, text="⚙️ Split Configuration")
        config_section.pack(fill='x', pady=(0, 10))
        
        config_frame = self.ui.create_frame(config_section)
        config_frame.pack(fill='x', padx=10, pady=10)
        
        # Split size configuration
        split_frame = self.ui.create_frame(config_frame)
        split_frame.pack(fill='x', pady=(0, 10))
        
        split_label = self.ui.create_styled_label(
            split_frame,
            text="SPLIT SIZE (emails per file):",
            font=('Courier', 10, 'bold')
        )
        split_label.pack(side='left')
        
        self.split_size_var = tk.IntVar(value=300)
        split_size_entry = ttk.Entry(
            split_frame,
            textvariable=self.split_size_var,
            font=('Courier', 10),
            width=10
        )
        split_size_entry.pack(side='left', padx=(10, 0))
        
        # Output folder configuration
        output_frame = self.ui.create_frame(config_frame)
        output_frame.pack(fill='x', pady=(0, 10))
        
        output_label = self.ui.create_styled_label(
            output_frame,
            text="OUTPUT FOLDER:",
            font=('Courier', 10, 'bold')
        )
        output_label.pack(side='left')
        
        self.output_folder_var = tk.StringVar()
        desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
        self.output_folder_var.set(desktop_path)
        
        output_entry = ttk.Entry(
            output_frame,
            textvariable=self.output_folder_var,
            font=('Courier', 10),
            width=30
        )
        output_entry.pack(side='left', padx=(10, 5))
        
        output_button = self.ui.create_styled_button(
            output_frame,
            text="📂 BROWSE",
            command=self.select_output_folder
        )
        output_button.pack(side='left')
        
        # File prefix configuration
        prefix_frame = self.ui.create_frame(config_frame)
        prefix_frame.pack(fill='x', pady=(0, 10))
        
        prefix_label = self.ui.create_styled_label(
            prefix_frame,
            text="FILE PREFIX:",
            font=('Courier', 10, 'bold')
        )
        prefix_label.pack(side='left')
        
        self.file_prefix_var = tk.StringVar(value="email_list")
        prefix_entry = ttk.Entry(
            prefix_frame,
            textvariable=self.file_prefix_var,
            font=('Courier', 10),
            width=20
        )
        prefix_entry.pack(side='left', padx=(10, 0))
        
        # Additional Options Section
        options_section = ttk.LabelFrame(self.main_container, text="🔧 Additional Options")
        options_section.pack(fill='x', pady=(0, 10))
        
        options_frame = self.ui.create_frame(options_section)
        options_frame.pack(fill='x', padx=10, pady=10)
        
        # Top emails file
        top_frame = self.ui.create_frame(options_frame)
        top_frame.pack(fill='x', pady=(0, 5))
        
        top_label = self.ui.create_styled_label(
            top_frame,
            text="ADD TOP EMAILS FROM FILE:",
            font=('Courier', 9, 'bold')
        )
        top_label.pack(side='left')
        
        self.add_top_file_path = tk.StringVar()
        top_button = self.ui.create_styled_button(
            top_frame,
            text="📁 SELECT",
            command=self.select_add_top_file
        )
        top_button.pack(side='left', padx=(10, 5))
        
        self.top_file_label = ttk.Label(
            top_frame,
            textvariable=self.add_top_file_path,
            font=('Segoe UI', 8)
        )
        self.top_file_label.pack(side='left', padx=(5, 0))
        
        # Bottom emails file
        bottom_frame = self.ui.create_frame(options_frame)
        bottom_frame.pack(fill='x', pady=(0, 5))
        
        bottom_label = self.ui.create_styled_label(
            bottom_frame,
            text="ADD BOTTOM EMAILS FROM FILE:",
            font=('Courier', 9, 'bold')
        )
        bottom_label.pack(side='left')
        
        self.add_bottom_file_path = tk.StringVar()
        bottom_button = self.ui.create_styled_button(
            bottom_frame,
            text="📁 SELECT",
            command=self.select_add_bottom_file
        )
        bottom_button.pack(side='left', padx=(10, 5))
        
        self.bottom_file_label = ttk.Label(
            bottom_frame,
            textvariable=self.add_bottom_file_path,
            font=('Segoe UI', 8)
        )
        self.bottom_file_label.pack(side='left', padx=(5, 0))
        
        # Interval emails file
        interval_frame = self.ui.create_frame(options_frame)
        interval_frame.pack(fill='x', pady=(0, 5))
        
        interval_label = self.ui.create_styled_label(
            interval_frame,
            text="ADD INTERVAL EMAILS FROM FILE:",
            font=('Courier', 9, 'bold')
        )
        interval_label.pack(side='left')
        
        self.add_after_file_path = tk.StringVar()
        interval_button = self.ui.create_styled_button(
            interval_frame,
            text="📁 SELECT",
            command=self.select_add_after_file
        )
        interval_button.pack(side='left', padx=(10, 5))
        
        self.interval_file_label = ttk.Label(
            interval_frame,
            textvariable=self.add_after_file_path,
            font=('Segoe UI', 8)
        )
        self.interval_file_label.pack(side='left', padx=(5, 0))
        
        # Interval configuration
        interval_config_frame = self.ui.create_frame(options_frame)
        interval_config_frame.pack(fill='x', pady=(0, 5))
        
        interval_config_label = self.ui.create_styled_label(
            interval_config_frame,
            text="ADD INTERVAL EMAILS AFTER EVERY:",
            font=('Courier', 9, 'bold')
        )
        interval_config_label.pack(side='left')
        
        self.add_after_interval_var = tk.IntVar(value=50)
        interval_config_entry = ttk.Entry(
            interval_config_frame,
            textvariable=self.add_after_interval_var,
            font=('Courier', 9),
            width=8
        )
        interval_config_entry.pack(side='left', padx=(10, 5))
        
        interval_config_label2 = self.ui.create_styled_label(
            interval_config_frame,
            text="emails",
            font=('Courier', 9)
        )
        interval_config_label2.pack(side='left')
        
        # Action Buttons Section
        action_section = ttk.LabelFrame(self.main_container, text="🎯 Actions")
        action_section.pack(fill='x', pady=(0, 10))
        
        action_frame = self.ui.create_frame(action_section)
        action_frame.pack(fill='x', padx=10, pady=10)
        
        # Preview button
        preview_button = self.ui.create_styled_button(
            action_frame,
            text="👁️ PREVIEW SPLIT",
            command=self.preview_split
        )
        preview_button.pack(side='left', padx=(0, 10))
        
        # Split button
        split_button = self.ui.create_styled_button(
            action_frame,
            text="✂️ SPLIT DATA",
            command=self.split_data
        )
        split_button.pack(side='left', padx=(0, 10))
        
        # Clear button
        clear_button = self.ui.create_styled_button(
            action_frame,
            text="🗑️ CLEAR ALL",
            command=self.clear_splitter
        )
        clear_button.pack(side='left')
        
        # Status Section
        status_section = ttk.LabelFrame(self.main_container, text="📊 Status")
        status_section.pack(fill='both', expand=True, pady=(0, 10))
        
        status_frame = self.ui.create_frame(status_section)
        status_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.splitter_status_text = self.ui.create_styled_text(
            status_frame,
            height=15,
            font=('Consolas', 9)
        )
        self.splitter_status_text.pack(fill='both', expand=True)
        
        # Initialize status
        self.splitter_status_text.insert('1.0', "Ready to split data. Select a file and configure split settings.\n")
        self.splitter_status_text.config(state='disabled')
    
    def select_splitter_file(self):
        """Select file for data splitting"""
        file_path = self.ui.show_file_dialog(
            "Select CSV or TXT File to Split",
            [("CSV files", "*.csv"), ("Text files", "*.txt"), ("All files", "*.*")]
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
        file_path = self.ui.show_file_dialog(
            "Select CSV/TXT File for Top Emails",
            [("CSV files", "*.csv"), ("Text files", "*.txt"), ("All files", "*.*")]
        )
        if file_path:
            self.add_top_file_path.set(file_path)
            self.update_splitter_status(f"Top emails file: {os.path.basename(file_path)}")
    
    def select_add_bottom_file(self):
        """Select CSV/TXT file for adding emails to bottom of each split file"""
        file_path = self.ui.show_file_dialog(
            "Select CSV/TXT File for Bottom Emails",
            [("CSV files", "*.csv"), ("Text files", "*.txt"), ("All files", "*.*")]
        )
        if file_path:
            self.add_bottom_file_path.set(file_path)
            self.update_splitter_status(f"Bottom emails file: {os.path.basename(file_path)}")
    
    def select_add_after_file(self):
        """Select CSV/TXT file for adding emails after every X emails"""
        file_path = self.ui.show_file_dialog(
            "Select CSV/TXT File for Interval Emails",
            [("CSV files", "*.csv"), ("Text files", "*.txt"), ("All files", "*.*")]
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
        
        # Run split in thread to avoid blocking UI
        def split_thread():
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
                    
                    # Add regular emails with interval emails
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
                        
                        # Add interval emails after every X emails
                        if add_after_interval > 0 and add_after_emails and (j + 1) % add_after_interval == 0:
                            final_chunk.extend(add_after_emails)
                            self.update_splitter_status(f"📤 Added {len(add_after_emails)} interval emails after email {j+1}")
                    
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
                self.ui.show_message(
                    "Split Complete",
                    f"Successfully split {total_emails:,} emails into {files_created} files!\n\n"
                    f"Output folder: {output_folder}",
                    "success"
                )
                
            except Exception as e:
                self.update_splitter_status(f"❌ Error during split: {str(e)}")
                self.ui.show_message("Split Error", f"Failed to split data: {str(e)}", "error")
        
        threading.Thread(target=split_thread, daemon=True).start()
    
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
    
    def clear_splitter(self):
        """Clear all splitter fields"""
        self.splitter_file_path.set("")
        self.split_size_var.set(300)
        self.file_prefix_var.set("email_list")
        # Keep output folder as desktop
        desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
        self.output_folder_var.set(desktop_path)
        # Clear additional email options
        self.add_top_file_path.set("")
        self.add_bottom_file_path.set("")
        self.add_after_file_path.set("")
        self.add_after_interval_var.set(50)
        self.clear_splitter_status()
    
    def get_widget(self):
        """Get the main widget for this splitter"""
        return self.main_container
