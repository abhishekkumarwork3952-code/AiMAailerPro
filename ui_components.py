import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import webbrowser

# Optional HTML preview renderers
try:
    from tkinterweb import HtmlFrame  # pip install tkinterweb
except Exception:
    HtmlFrame = None
try:
    from tkhtmlview import HTMLLabel  # pip install tkhtmlview
except Exception:
    HTMLLabel = None

class UIComponents:
    """UI Components and styling for the application"""
    
    def __init__(self):
        self.highlight_color = "#0070ba"
        self.success_color = "#28a745"
        self.error_color = "#dc3545"
        self.warning_color = "#ffc107"
        self.info_color = "#17a2b8"
    
    def create_styled_button(self, parent, text, command, **kwargs):
        """Create a styled button"""
        button = ttk.Button(parent, text=text, command=command, **kwargs)
        return button
    
    def create_styled_label(self, parent, text, **kwargs):
        """Create a styled label"""
        label = ttk.Label(parent, text=text, **kwargs)
        return label
    
    def create_styled_entry(self, parent, **kwargs):
        """Create a styled entry"""
        entry = ttk.Entry(parent, **kwargs)
        return entry
    
    def create_styled_text(self, parent, **kwargs):
        """Create a styled text widget"""
        text_widget = scrolledtext.ScrolledText(parent, **kwargs)
        return text_widget
    
    def create_progress_bar(self, parent, **kwargs):
        """Create a progress bar"""
        progress = ttk.Progressbar(parent, mode='determinate', **kwargs)
        return progress
    
    def create_notebook(self, parent, **kwargs):
        """Create a notebook (tabbed interface)"""
        notebook = ttk.Notebook(parent, **kwargs)
        return notebook
    
    def create_frame(self, parent, **kwargs):
        """Create a frame"""
        frame = ttk.Frame(parent, **kwargs)
        return frame
    
    def create_treeview(self, parent, columns, **kwargs):
        """Create a treeview widget"""
        tree = ttk.Treeview(parent, columns=columns, show='headings', **kwargs)
        return tree
    
    def setup_treeview_columns(self, tree, columns):
        """Setup treeview columns"""
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100, anchor='center')
    
    def create_html_preview(self, parent, html_content):
        """Create HTML preview widget"""
        if HtmlFrame:
            try:
                html_frame = HtmlFrame(parent)
                html_frame.load_html(html_content)
                return html_frame
            except:
                pass
        
        if HTMLLabel:
            try:
                html_label = HTMLLabel(parent, html=html_content)
                return html_label
            except:
                pass
        
        # Fallback to text widget
        text_widget = self.create_styled_text(parent, height=20, width=80)
        text_widget.insert('1.0', html_content)
        text_widget.config(state='disabled')
        return text_widget
    
    def show_message(self, title, message, message_type="info"):
        """Show a message box"""
        if message_type == "error":
            messagebox.showerror(title, message)
        elif message_type == "warning":
            messagebox.showwarning(title, message)
        elif message_type == "success":
            messagebox.showinfo(title, message)
        else:
            messagebox.showinfo(title, message)
    
    def show_yes_no_dialog(self, title, message):
        """Show a yes/no dialog"""
        return messagebox.askyesno(title, message)
    
    def show_file_dialog(self, title, file_types):
        """Show file dialog"""
        return filedialog.askopenfilename(title=title, filetypes=file_types)
    
    def show_save_dialog(self, title, file_types):
        """Show save file dialog"""
        return filedialog.asksaveasfilename(title=title, filetypes=file_types)
    
    def open_url(self, url):
        """Open URL in browser"""
        try:
            webbrowser.open(url)
        except:
            self.show_message("Error", f"Could not open URL: {url}", "error")
    
    def create_status_bar(self, parent):
        """Create a status bar"""
        status_frame = self.create_frame(parent)
        status_label = self.create_styled_label(status_frame, text="Ready", font=('Segoe UI', 9))
        status_label.pack(side='left', padx=5)
        return status_frame, status_label
    
    def create_menu_bar(self, parent, menu_items):
        """Create a menu bar"""
        menubar = tk.Menu(parent)
        parent.config(menu=menubar)
        
        for menu_name, menu_commands in menu_items.items():
            menu = tk.Menu(menubar, tearoff=0)
            menubar.add_cascade(label=menu_name, menu=menu)
            
            for command_name, command_func in menu_commands.items():
                if command_name == "separator":
                    menu.add_separator()
                else:
                    menu.add_command(label=command_name, command=command_func)
        
        return menubar
    
    def create_toolbar(self, parent, toolbar_items):
        """Create a toolbar"""
        toolbar = self.create_frame(parent)
        
        for item in toolbar_items:
            if item == "separator":
                separator = ttk.Separator(toolbar, orient='vertical')
                separator.pack(side='left', fill='y', padx=5, pady=5)
            else:
                button = self.create_styled_button(
                    toolbar, 
                    text=item['text'], 
                    command=item['command']
                )
                button.pack(side='left', padx=2, pady=2)
        
        return toolbar
    
    def create_scrollable_frame(self, parent, **kwargs):
        """Create a scrollable frame"""
        # Create main frame
        main_frame = self.create_frame(parent, **kwargs)
        
        # Create canvas
        canvas = tk.Canvas(main_frame)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = self.create_frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        return scrollable_frame
    
    def center_window(self, window, width=None, height=None):
        """Center window on screen"""
        window.update_idletasks()
        
        if width is None:
            width = window.winfo_width()
        if height is None:
            height = window.winfo_height()
        
        x = (window.winfo_screenwidth() // 2) - (width // 2)
        y = (window.winfo_screenheight() // 2) - (height // 2)
        
        window.geometry(f"{width}x{height}+{x}+{y}")
    
    def create_loading_dialog(self, parent, title="Loading..."):
        """Create a loading dialog"""
        dialog = tk.Toplevel(parent)
        dialog.title(title)
        dialog.geometry("300x100")
        dialog.resizable(False, False)
        dialog.transient(parent)
        dialog.grab_set()
        
        # Center dialog
        self.center_window(dialog, 300, 100)
        
        # Add loading label
        loading_label = self.create_styled_label(dialog, text="Please wait...", font=('Segoe UI', 12))
        loading_label.pack(pady=20)
        
        # Add progress bar
        progress = self.create_progress_bar(dialog, mode='indeterminate')
        progress.pack(pady=10, padx=20, fill='x')
        progress.start()
        
        return dialog
    
    def update_loading_dialog(self, dialog, text):
        """Update loading dialog text"""
        for widget in dialog.winfo_children():
            if isinstance(widget, ttk.Label):
                widget.config(text=text)
                break
    
    def close_loading_dialog(self, dialog):
        """Close loading dialog"""
        if dialog and dialog.winfo_exists():
            dialog.destroy()
