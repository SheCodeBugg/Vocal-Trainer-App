# ui/settings_tab.py
import tkinter as tk
from tkinter import ttk

class SettingsTab:
    """Settings tab UI"""
    
    def __init__(self, parent, settings=None):
        self.settings = settings
        self.frame = ttk.Frame(parent)  # main container for this tab

        # Title
        title = ttk.Label(self.frame, text="Settings", font=("Arial", 16, "bold"))
        title.pack(pady=10)

        # Sample rate setting
        self.sample_rate_var = tk.IntVar(value=getattr(self.settings, 'sample_rate', 44100))
        sample_rate_frame = ttk.Frame(self.frame)
        sample_rate_frame.pack(pady=5, fill=tk.X, padx=10)
        ttk.Label(sample_rate_frame, text="Sample Rate:").pack(side=tk.LEFT)
        ttk.Entry(sample_rate_frame, textvariable=self.sample_rate_var, width=10).pack(side=tk.LEFT)

        # Chunk size setting
        self.chunk_size_var = tk.IntVar(value=getattr(self.settings, 'chunk_size', 4096))
        chunk_frame = ttk.Frame(self.frame)
        chunk_frame.pack(pady=5, fill=tk.X, padx=10)
        ttk.Label(chunk_frame, text="Chunk Size:").pack(side=tk.LEFT)
        ttk.Entry(chunk_frame, textvariable=self.chunk_size_var, width=10).pack(side=tk.LEFT)

        # Apply button
        self.apply_btn = ttk.Button(self.frame, text="Apply Settings", command=self.apply_settings)
        self.apply_btn.pack(pady=10)

    def apply_settings(self):
        if self.settings:
            self.settings.sample_rate = self.sample_rate_var.get()
            self.settings.chunk_size = self.chunk_size_var.get()
            ttk.Label(self.frame, text="Settings applied successfully.", foreground="green").pack(pady=5)
