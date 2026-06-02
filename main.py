import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
import os
import threading
import json
from organizer import organize_files
from duplicate_detector import find_duplicates
from undo_manager import undo_last_operation
from report_generator import generate_report
from logger import log_operation
from config import REPORT_FILE
from config_manager import load_settings, save_settings
from db_manager import log_audit, get_audit_history

# --- MODERN PROFESSIONAL THEME CONSTANTS ---
BG_BASE = "#0F172A"       # Slate 900
BG_SIDEBAR = "#1E293B"    # Slate 800
BG_CARD = "#1E293B"       # Slate 800
ACCENT = "#6366F1"        # Indigo 500
ACCENT_HOVER = "#4F46E5"  # Indigo 600
TEXT_PRIMARY = "#F8FAFC"  # Slate 50
TEXT_SECONDARY = "#94A3B8" # Slate 400
SUCCESS = "#10B981"       # Emerald 500
ERROR = "#EF4444"         # Rose 500
BORDER = "#334155"        # Slate 700

class SmartFileOrganizerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart File Organizer Pro")
        self.root.geometry("1000x750")
        self.root.configure(bg=BG_BASE)
        self.root.minsize(900, 700)
        
        # --- STYLING ---
        self.setup_styles()

        # --- SIDEBAR ---
        self.sidebar = tk.Frame(root, bg=BG_SIDEBAR, width=240)
        self.sidebar.pack(side=tk.LEFT, fill='y')
        self.sidebar.pack_propagate(False)

        # App Identity
        self.brand_frame = tk.Frame(self.sidebar, bg=BG_SIDEBAR, pady=30)
        self.brand_frame.pack(fill='x')
        tk.Label(self.brand_frame, text="SFO PRO", font=("Segoe UI", 24, "bold"), 
                 bg=BG_SIDEBAR, fg=ACCENT).pack()
        tk.Label(self.brand_frame, text="File Management Suite", font=("Segoe UI", 9), 
                 bg=BG_SIDEBAR, fg=TEXT_SECONDARY).pack()

        # Navigation-like Buttons
        self.nav_frame = tk.Frame(self.sidebar, bg=BG_SIDEBAR, pady=20)
        self.nav_frame.pack(fill='both', expand=True)

        self.btn_audit = self.create_nav_btn(self.nav_frame, "Audit Logs", self.view_audit_logs)
        self.btn_settings = self.create_nav_btn(self.nav_frame, "Settings", self.open_settings)
        self.btn_undo = self.create_nav_btn(self.nav_frame, "Undo History", self.start_undo)

        # App Info (Bottom of Sidebar)
        self.info_frame = tk.Frame(self.sidebar, bg=BG_SIDEBAR, pady=20)
        self.info_frame.pack(side=tk.BOTTOM, fill='x')
        tk.Label(self.info_frame, text="Version 3.0.0", font=("Segoe UI", 8), 
                 bg=BG_SIDEBAR, fg=TEXT_SECONDARY).pack()

        # --- MAIN CONTENT ---
        self.main_content = tk.Frame(root, bg=BG_BASE, padx=30, pady=30)
        self.main_content.pack(side=tk.RIGHT, fill='both', expand=True)

        # Header Row
        self.header_frame = tk.Frame(self.main_content, bg=BG_BASE)
        self.header_frame.pack(fill='x', pady=(0, 20))
        
        tk.Label(self.header_frame, text="Welcome back,", font=("Segoe UI", 12), 
                 bg=BG_BASE, fg=TEXT_SECONDARY).pack(anchor="w")
        tk.Label(self.header_frame, text="Ready to organize your files?", font=("Segoe UI", 20, "bold"), 
                 bg=BG_BASE, fg=TEXT_PRIMARY).pack(anchor="w")

        # Path Selection Card
        self.path_card = tk.Frame(self.main_content, bg=BG_CARD, padx=20, pady=20, 
                                  highlightthickness=1, highlightbackground=BORDER)
        self.path_card.pack(fill='x', pady=10)

        tk.Label(self.path_card, text="Target Directory", font=("Segoe UI", 10, "bold"), 
                 bg=BG_CARD, fg=TEXT_PRIMARY).pack(anchor="w", pady=(0, 10))
        
        self.path_input_frame = tk.Frame(self.path_card, bg=BG_CARD)
        self.path_input_frame.pack(fill='x')
        
        self.entry_path = tk.Entry(self.path_input_frame, bg=BG_BASE, fg=TEXT_PRIMARY, 
                                   insertbackground=TEXT_PRIMARY, font=("Segoe UI", 10),
                                   bd=0, highlightthickness=1, highlightbackground=BORDER)
        self.entry_path.pack(side=tk.LEFT, expand=True, fill='x', ipady=8, padx=(0, 10))
        
        self.btn_browse = tk.Button(self.path_input_frame, text="Browse Folder", 
                                    font=("Segoe UI", 10, "bold"), bg=ACCENT, fg="white",
                                    activebackground=ACCENT_HOVER, activeforeground="white",
                                    relief="flat", padx=20, command=self.browse_folder)
        self.btn_browse.pack(side=tk.RIGHT)

        # Primary Actions Row
        self.actions_frame = tk.Frame(self.main_content, bg=BG_BASE)
        self.actions_frame.pack(fill='x', pady=20)

        self.btn_organize = tk.Button(self.actions_frame, text="Start Organization", 
                                       font=("Segoe UI", 11, "bold"), bg=SUCCESS, fg="white",
                                       activebackground="#059669", activeforeground="white",
                                       relief="flat", width=25, pady=12, command=self.start_organize)
        self.btn_organize.pack(side=tk.LEFT, padx=(0, 10))

        self.btn_duplicates = tk.Button(self.actions_frame, text="Find Duplicates", 
                                         font=("Segoe UI", 11, "bold"), bg=BG_CARD, fg=TEXT_PRIMARY,
                                         activebackground=BORDER, activeforeground=TEXT_PRIMARY,
                                         relief="flat", width=25, pady=12, command=self.start_duplicates)
        self.btn_duplicates.pack(side=tk.LEFT)

        # Console Card
        self.console_card = tk.Frame(self.main_content, bg=BG_CARD, padx=20, pady=20,
                                     highlightthickness=1, highlightbackground=BORDER)
        self.console_card.pack(fill='both', expand=True, pady=10)

        self.console_header = tk.Frame(self.console_card, bg=BG_CARD)
        self.console_header.pack(fill='x', pady=(0, 10))
        
        tk.Label(self.console_header, text="Activity Console", font=("Segoe UI", 10, "bold"), 
                 bg=BG_CARD, fg=TEXT_PRIMARY).pack(side=tk.LEFT)
        
        self.btn_report = tk.Button(self.console_header, text="View Detailed Report", 
                                    font=("Segoe UI", 9), bg=BG_CARD, fg=ACCENT,
                                    activebackground=BG_CARD, relief="flat", command=self.view_report)
        self.btn_report.pack(side=tk.RIGHT)

        self.log_area = scrolledtext.ScrolledText(self.console_card, bg="#000000", fg=SUCCESS, 
                                                 insertbackground=SUCCESS, font=("Consolas", 10),
                                                 bd=0, highlightthickness=0)
        self.log_area.pack(fill='both', expand=True)

        # Status & Progress Footer
        self.footer = tk.Frame(self.main_content, bg=BG_BASE)
        self.footer.pack(fill='x', pady=(20, 0))

        self.status_label = tk.Label(self.footer, text="System Ready", font=("Segoe UI", 9), 
                                     bg=BG_BASE, fg=TEXT_SECONDARY)
        self.status_label.pack(side=tk.LEFT)

        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(self.footer, variable=self.progress_var, maximum=100, 
                                            style="Pro.Horizontal.TProgressbar", length=300)
        self.progress_bar.pack(side=tk.RIGHT)

    def setup_styles(self):
        style = ttk.Style()
        try:
            style.theme_use('clam')
        except:
            pass
        style.configure("Pro.Horizontal.TProgressbar", 
                        troughcolor=BG_CARD, 
                        background=ACCENT, 
                        thickness=8,
                        borderwidth=0)

    def create_nav_btn(self, parent, text, command):
        btn = tk.Button(parent, text=text, font=("Segoe UI", 10), bg=BG_SIDEBAR, fg=TEXT_SECONDARY,
                        activebackground=ACCENT, activeforeground="white", 
                        relief="flat", anchor="w", padx=25, pady=12, bd=0, command=command)
        btn.pack(fill='x')
        btn.bind("<Enter>", lambda e: btn.config(bg="#2D3A4F", fg=TEXT_PRIMARY))
        btn.bind("<Leave>", lambda e: btn.config(bg=BG_SIDEBAR, fg=TEXT_SECONDARY))
        return btn

    def browse_folder(self):
        folder_selected = filedialog.askdirectory()
        if folder_selected:
            self.log_area.delete("1.0", tk.END)
            self.entry_path.delete(0, tk.END)
            self.entry_path.insert(0, folder_selected)
            self.update_log(f"Target selected: {folder_selected}")
            self.update_log("Console cleared for new session.")

    def update_log(self, message):
        def write_to_log():
            self.log_area.insert(tk.END, f"[LOG] {message}\n")
            self.log_area.see(tk.END)
        self.root.after(0, write_to_log)

    def set_busy(self, is_busy, status="Processing..."):
        def update_ui():
            state = tk.DISABLED if is_busy else tk.NORMAL
            self.btn_organize.config(state=state)
            self.btn_duplicates.config(state=state)
            self.btn_browse.config(state=state)
            self.btn_audit.config(state=state)
            self.btn_settings.config(state=state)
            self.btn_undo.config(state=state)
            self.status_label.config(text=status if is_busy else "System Ready",
                                     fg=ACCENT if is_busy else TEXT_SECONDARY)
            if not is_busy:
                self.progress_var.set(0)
        self.root.after(0, update_ui)

    def start_organize(self):
        path = self.entry_path.get()
        if not path:
            messagebox.showwarning("Warning", "Please select a target directory.")
            return
        self.set_busy(True, "Organizing files...")
        self.root.after(0, lambda: self.progress_var.set(10))
        threading.Thread(target=self.run_organize, args=(path,), daemon=True).start()

    def run_organize(self, path):
        self.update_log(f"PHASE 1: Starting file categorization in {path}...")
        result = organize_files(path)
        
        if result["status"] == "success":
            self.update_log(f"PHASE 1 COMPLETE: {result['moved']} files categorized.")
            
            self.update_log("PHASE 2: Scanning for content duplicates...")
            self.root.after(0, lambda: self.status_label.config(text="Scanning for duplicates (Finalizing report)..."))
            self.root.after(0, lambda: self.progress_var.set(60))
            
            # This scan is recursive to find duplicates across the new category folders
            dup_result = find_duplicates(path, recursive=True) 
            
            result["duplicates"] = len(dup_result.get("duplicates", []))
            self.update_log(f"PHASE 2 COMPLETE: {result['duplicates']} duplicate sets identified.")
            
            report = generate_report(result)
            log_audit("ORGANIZE", f"Path: {path}, Files: {result['moved']}")
            
            self.root.after(0, lambda: self.progress_var.set(100))
            self.root.after(0, lambda: self.finish_organize(report))
        else:
            self.root.after(0, lambda: self.handle_error(result["message"]))

    def finish_organize(self, report):
        self.update_log("Sequence complete.")
        self.update_log(report)
        self.set_busy(False)
        messagebox.showinfo("Success", "Organization completed successfully.")

    def start_duplicates(self):
        path = self.entry_path.get()
        if not path:
            messagebox.showwarning("Warning", "Please select a target directory.")
            return
        self.set_busy(True, "Scanning for duplicates...")
        self.root.after(0, lambda: self.progress_var.set(20))
        threading.Thread(target=self.run_duplicates, args=(path,), daemon=True).start()

    def run_duplicates(self, path):
        self.update_log("Scanning directory for identical files...")
        result = find_duplicates(path)
        log_audit("SCAN_DUPLICATES", f"Path: {path}")
        self.root.after(0, lambda: self.progress_var.set(100))
        self.root.after(0, lambda: self.finish_duplicates(result))

    def finish_duplicates(self, result):
        if result["status"] == "success":
            dups = result["duplicates"]
            self.update_log(f"Scan complete: {len(dups)} duplicate sets detected.")
            messagebox.showinfo("Results", f"Found {len(dups)} duplicate sets.")
        else:
            messagebox.showerror("Error", result["message"])
        self.set_busy(False)

    def start_undo(self):
        confirm = messagebox.askyesno("Undo Operation", "Are you sure you want to revert the last operation?")
        if confirm:
            self.set_busy(True, "Undoing last action...")
            threading.Thread(target=self.run_undo, daemon=True).start()

    def run_undo(self):
        result = undo_last_operation()
        if result["status"] == "success":
            log_audit("UNDO", f"Files Restored: {result['undone_count']}")
        self.root.after(0, lambda: self.progress_var.set(100))
        self.root.after(0, lambda: self.finish_undo(result))

    def finish_undo(self, result):
        if result["status"] == "success":
            self.update_log(f"Success: {result['undone_count']} files restored.")
            messagebox.showinfo("Success", f"{result['undone_count']} files restored.")
        else:
            messagebox.showerror("Error", result["message"])
        self.set_busy(False)

    def handle_error(self, message):
        self.update_log(f"Error encountered: {message}")
        messagebox.showerror("Error", message)
        self.set_busy(False)

    def view_report(self):
        if os.path.exists(REPORT_FILE):
            with open(REPORT_FILE, "r", encoding="utf-8") as f:
                report_content = f.read()
            self.show_pro_window("Organization Report", report_content)
        else:
            messagebox.showinfo("Info", "No report found. Please run organization first.")

    def view_audit_logs(self):
        logs = get_audit_history()
        content = f"{'ID':<4} | {'TIMESTAMP':<20} | {'USER':<15} | {'OP':<15} | {'DETAILS'}\n"
        content += "-"*100 + "\n"
        for log in logs:
            content += f"{log[0]:<4} | {log[1]:<20} | {log[2]:<15} | {log[3]:<15} | {log[4]}\n"
        self.show_pro_window("Audit History Registry", content)

    def show_pro_window(self, title, content):
        win = tk.Toplevel(self.root)
        win.title(title)
        win.geometry("800x500")
        win.configure(bg=BG_BASE)
        
        tk.Label(win, text=title, font=("Segoe UI", 14, "bold"), bg=BG_BASE, fg=TEXT_PRIMARY, pady=20).pack()
        txt = scrolledtext.ScrolledText(win, bg="#000000", fg=SUCCESS, font=("Consolas", 9), bd=0)
        txt.pack(padx=30, pady=(0, 30), fill='both', expand=True)
        txt.insert(tk.END, content)
        txt.config(state=tk.DISABLED)

    def open_settings(self):
        win = tk.Toplevel(self.root)
        win.title("System Settings")
        win.geometry("600x650")
        win.configure(bg=BG_BASE)
        
        settings = load_settings()
        
        tk.Label(win, text="File Extension Mappings", font=("Segoe UI", 11, "bold"), bg=BG_BASE, fg=TEXT_PRIMARY).pack(pady=(20, 5), padx=30, anchor="w")
        mapping_text = scrolledtext.ScrolledText(win, height=18, bg="#000000", fg=SUCCESS, font=("Consolas", 10), insertbackground=SUCCESS, bd=0)
        mapping_text.insert(tk.END, json.dumps(settings["EXTENSION_MAPPING"], indent=4))
        mapping_text.pack(padx=30, fill='x')
        
        tk.Label(win, text="Exclusion List (CSV)", font=("Segoe UI", 11, "bold"), bg=BG_BASE, fg=TEXT_PRIMARY).pack(pady=(20, 5), padx=30, anchor="w")
        exclusion_entry = tk.Entry(win, bg="#000000", fg=SUCCESS, font=("Consolas", 10), bd=0, insertbackground=SUCCESS, highlightthickness=1, highlightbackground=BORDER)
        exclusion_entry.insert(0, ", ".join(settings["EXCLUSION_LIST"]))
        exclusion_entry.pack(padx=30, fill='x', pady=5, ipady=5)
        
        def save():
            try:
                settings["EXTENSION_MAPPING"] = json.loads(mapping_text.get("1.0", tk.END))
                settings["EXCLUSION_LIST"] = [x.strip() for x in exclusion_entry.get().split(",")]
                if save_settings(settings):
                    messagebox.showinfo("Success", "Settings saved successfully.")
                    win.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Invalid schema: {e}")

        tk.Button(win, text="Save Changes", bg=ACCENT, fg="white", font=("Segoe UI", 10, "bold"), relief="flat", pady=12, padx=40, command=save).pack(pady=30)

if __name__ == "__main__":
    root = tk.Tk()
    app = SmartFileOrganizerGUI(root)
    root.mainloop()
