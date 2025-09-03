# ui/practice_tab.py

import tkinter as tk
from tkinter import ttk


class PracticeTab:
    """Practice tab UI"""

    def __init__(self, parent, app):
        self.app = app  # Reference to main app
        self.frame = ttk.Frame(parent)

        # Title
        title = ttk.Label(self.frame, text="Practice Mode", font=("Arial", 16, "bold"))
        title.pack(pady=10)

        # Pitch display
        self.pitch_label = ttk.Label(
            self.frame,
            text="Current Pitch: --",
            font=("Arial", 12)
        )
        self.pitch_label.pack(pady=5)

        # Start/Stop controls
        btn_frame = ttk.Frame(self.frame)
        btn_frame.pack(pady=10)

        self.start_btn = ttk.Button(btn_frame, text="Start", command=self.start_practice)
        self.start_btn.grid(row=0, column=0, padx=5)

        self.stop_btn = ttk.Button(
            btn_frame, text="Stop", command=self.stop_practice, state=tk.DISABLED
        )
        self.stop_btn.grid(row=0, column=1, padx=5)

    # ------------------------
    # Button actions
    # ------------------------
    def start_practice(self):
        """User pressed Start -> begin recording"""
        self.app.start_recording()
        self.set_recording_state(True)
        self.pitch_label.config(text="Listening...")

    def stop_practice(self):
        """User pressed Stop -> stop recording"""
        self.app.stop_recording()
        self.set_recording_state(False)
        self.pitch_label.config(text="Current Pitch: --")

    # ------------------------
    # State + UI updates
    # ------------------------
    def update_pitch_display(self, frequency, note_name, octave):
        """Update pitch label with latest detected frequency"""
        self.pitch_label.config(text=f"{frequency:.2f} Hz ({note_name}{octave})")

    def set_recording_state(self, is_recording):
        """Enable/disable buttons depending on recording state"""
        if is_recording:
            self.start_btn.config(state="disabled")
            self.stop_btn.config(state="normal")
        else:
            self.start_btn.config(state="normal")
            self.stop_btn.config(state="disabled")
