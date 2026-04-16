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
        
        self.progress = ttk.Progressbar(progress_frame, mode="indeterminate")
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
        self.progress.start()
        self.status_label.config(text="Running...")
        
        thread = threading.Thread(target=self._execute_check, daemon=True)
        thread.start()
    
    def _execute_check(self):
        """Run the health check"""
        try:
            import os
            # Set UTF-8 encoding for subprocess
            env = os.environ.copy()
            env["PYTHONIOENCODING"] = "utf-8"
            
            script_dir = os.path.dirname(os.path.abspath(__file__))
            script_path = os.path.join(script_dir, "advanced_cli.py")
            
            if not os.path.exists(script_path):
                self.log("Error: advanced_cli.py not found!")
                return
            
            # Build command line arguments based on checkbox selections
            args = [sys.executable, script_path]
            
            # Check options
            if not self.full_check_var.get():
                args.append("--skip-disk")
                args.append("--skip-ram")
                args.append("--skip-network")
                args.append("--skip-processes")
            
            # Cleanup option
            if not self.cleanup_var.get():
                args.append("--no-cleanup")
            
            # Format options
            json_enabled = self.json_var.get()
            txt_enabled = self.txt_var.get()
            
            if json_enabled and txt_enabled:
                args.extend(["--format", "all"])
            elif json_enabled and not txt_enabled:
                args.extend(["--format", "json"])
            elif txt_enabled and not json_enabled:
                args.extend(["--format", "txt"])
            else:
                # Both unchecked - do not save reports
                args.extend(["--format", "none"])
            
            self.log("Starting IT Health Check...\n")
            self.log("="*70)
            
            result = subprocess.run(
                args,
                capture_output=True,
                text=True,
                timeout=300,
                encoding="utf-8",
                env=env
            )
            
            # Ensure stdout and stderr are strings, not None
            output = result.stdout if result.stdout else ""
            errors = result.stderr if result.stderr else ""
            
            if output:
                self.log(output)
            
            if errors and "Exception" not in errors:
                self.log(errors)
            
            self.log("="*70)
            self.log("\nCheck completed!")
            
            messagebox.showinfo("Success", "Health check completed successfully!")
            
        except subprocess.TimeoutExpired:
            self.log("Error: Script timeout!")
            messagebox.showerror("Error", "Script execution timeout")
        except Exception as e:
            self.log(f"Error: {str(e)}")
            messagebox.showerror("Error", f"Error: {str(e)}")
        finally:
            self.running = False
            self.start_btn.config(state="normal")
            self.stop_btn.config(state="disabled")
            self.progress.stop()
            self.status_label.config(text="Ready")
    
    def stop_check(self):
        """Stop the check"""
        self.running = False
        self.log("\nStopped by user")
        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
        self.progress.stop()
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
