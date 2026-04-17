#!/usr/bin/env python3
# IT Health Check - GUI Launcher
# Copyright (c) 2026 Marcel Górski
# Licensed under the MIT License - see LICENSE file for details
"""
IT Health Check - Simple GUI Launcher
Graphical interface for running Health Check
"""

import sys
import os
import threading
import subprocess

try:
    import tkinter as tk
    from tkinter import ttk, messagebox, scrolledtext
except ImportError:
    print("❌ tkinter not found! It is usually included with Python on Windows.")
    print("Run: python -m pip install tkinter")
    sys.exit(1)


class ITHealthCheckGUI:
    """GUI for IT Health Check"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("IT Health Check & Automation")
        self.root.geometry("900x700")
        self.root.resizable(True, True)
        
        # Setup UI
        self._setup_ui()
        self.running = False
        
    def _setup_ui(self):
        """Setup GUI components"""
        
        # Header
        header = ttk.Frame(self.root)
        header.pack(fill="x", padx=10, pady=10)
        
        title = ttk.Label(header, text="IT HEALTH CHECK & AUTOMATION", 
                         font=("Arial", 16, "bold"))
        title.pack(side="left")
        
        # Options
        options_frame = ttk.LabelFrame(self.root, text="Options", padding=10)
        options_frame.pack(fill="x", padx=10, pady=5)
        
        self.full_check_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="Full check (disk, RAM, network, processes, cleanup)",
                       variable=self.full_check_var).pack(anchor="w")
        
        self.cleanup_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="Clean temporary files",
                       variable=self.cleanup_var).pack(anchor="w")
        
        self.json_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="Save to JSON",
                       variable=self.json_var).pack(anchor="w")
        
        self.txt_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="Save to TXT",
                       variable=self.txt_var).pack(anchor="w")
        
        # Buttons
        buttons_frame = ttk.Frame(self.root)
        buttons_frame.pack(fill="x", padx=10, pady=10)
        
        self.start_btn = ttk.Button(buttons_frame, text="Run Check",
                                    command=self.run_check)
        self.start_btn.pack(side="left", padx=5)
        
        self.stop_btn = ttk.Button(buttons_frame, text="Stop",
                                   command=self.stop_check, state="disabled")
        self.stop_btn.pack(side="left", padx=5)
        
        ttk.Button(buttons_frame, text="Open Reports",
                  command=self.open_reports).pack(side="left", padx=5)
        
        ttk.Button(buttons_frame, text="Exit",
                  command=self.root.quit).pack(side="right", padx=5)
        
        # Status
        status_frame = ttk.LabelFrame(self.root, text="Status", padding=10)
        status_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        self.output = scrolledtext.ScrolledText(status_frame, height=20, width=100,
                                               font=("Consolas", 9))
        self.output.pack(fill="both", expand=True)
        
        # Progress
        progress_frame = ttk.Frame(self.root)
        progress_frame.pack(fill="x", padx=10, pady=5)
        
        self.progress = ttk.Progressbar(progress_frame, mode="determinate", value=0)
        self.progress.pack(fill="x", side="left", expand=True, padx=(0, 10))
        
        self.status_label = ttk.Label(progress_frame, text="Gotowy", width=20)
        self.status_label.pack(side="right")
    
    def log(self, message):
        """Add message to log"""
        self.output.insert("end", message + "\n")
        self.output.see("end")
        self.root.update()
    
    def run_check(self):
        """Run check in new thread"""
        if self.running:
            return
        
        self.running = True
        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self.output.delete("1.0", "end")
        self.progress['value'] = 0
        self.status_label.config(text="Running...")
        
        thread = threading.Thread(target=self._execute_check, daemon=True)
        thread.start()
    
    def _execute_check(self):
        """Run the health check"""
        try:
            import sys
            import io
            from contextlib import redirect_stdout, redirect_stderr
            
            self.log("Starting IT Health Check...\n")
            self.log("="*70)
            
            # Import and run directly in this process
            from advanced_cli import run_cli
            
            # Set sys.argv for run_cli()
            sys.argv = ["IT-Health-Check"]
            
            if not self.full_check_var.get():
                sys.argv.extend(["--skip-disk", "--skip-ram", "--skip-network", "--skip-processes"])
            
            if not self.cleanup_var.get():
                sys.argv.append("--no-cleanup")
            
            json_enabled = self.json_var.get()
            txt_enabled = self.txt_var.get()
            
            if json_enabled and txt_enabled:
                sys.argv.extend(["--format", "all"])
            elif json_enabled and not txt_enabled:
                sys.argv.extend(["--format", "json"])
            elif txt_enabled and not json_enabled:
                sys.argv.extend(["--format", "txt"])
            else:
                sys.argv.extend(["--format", "none"])
            
            # Capture stdout while running
            stdout_capture = io.StringIO()
            stderr_capture = io.StringIO()
            
            with redirect_stdout(stdout_capture):
                with redirect_stderr(stderr_capture):
                    run_cli()
            
            # Display captured output
            output = stdout_capture.getvalue()
            errors = stderr_capture.getvalue()
            
            if output:
                self.log(output)
            
            if errors:
                self.log(f"\nStderr:\n{errors}")
            
            self.log("="*70)
            self.log("\nCheck completed!")
            
        except Exception as e:
            self.log(f"\n❌ ERROR: {str(e)}")
            import traceback
            self.log("\nTraceback:")
            self.log(traceback.format_exc())
        
        finally:
            # Show full green bar
            self.progress['value'] = 100
            self.root.update()
            
            # Reset UI state
            self.running = False
            self.start_btn.config(state="normal")
            self.stop_btn.config(state="disabled")
            self.status_label.config(text="Ready")
    
    def stop_check(self):
        """Stop the check"""
        self.running = False
        self.log("\nStopped by user")
        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
        self.progress.stop()
        self.progress['value'] = 0
        self.status_label.config(text="Stopped")
    
    def open_reports(self):
        """Open reports folder"""
        reports_dir = os.path.expanduser(r"~\ITHealthCheck_Reports")
        
        if not os.path.exists(reports_dir):
            messagebox.showwarning("Info", "Reports folder does not exist yet.\n"
                                  "Run a check first.")
            return
        
        # Open in Explorer
        if sys.platform == "win32":
            os.startfile(reports_dir)
        elif sys.platform == "darwin":
            subprocess.run(["open", reports_dir])
        else:
            subprocess.run(["xdg-open", reports_dir])


def main():
    """Main entry point"""
    root = tk.Tk()
    gui = ITHealthCheckGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
