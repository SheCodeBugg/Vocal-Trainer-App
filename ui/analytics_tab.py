# ui/analytics_tab.py
import tkinter as tk
from tkinter import ttk

class AnalyticsTab:
    """Analytics tab UI"""
    
    def __init__(self, parent, voice_range_analyzer=None):
        self.voice_range_analyzer = voice_range_analyzer
        self.frame = ttk.Frame(parent)  # main container for this tab

        # Title
        title = ttk.Label(self.frame, text="Analytics", font=("Arial", 16, "bold"))
        title.pack(pady=10)

        # Summary display
        self.summary_label = ttk.Label(
            self.frame,
            text="Vocal analytics will appear here.",
            wraplength=600,
            font=("Arial", 12)
        )
        self.summary_label.pack(pady=10)

        # Refresh button
        self.refresh_btn = ttk.Button(self.frame, text="Refresh Analytics", command=self.refresh_analytics)
        self.refresh_btn.pack(pady=5)

    def refresh_analytics(self):
        if self.voice_range_analyzer:
            report = self.voice_range_analyzer.finalize_session()
            summary_text = (
                f"Range: {report['vocal_range']}\n"
                f"Stability Score: {report['stability_metrics']['stability_score'] if report['stability_metrics'] else 'N/A'}\n"
                f"Most Used Notes: {', '.join([n[0] for n in report['most_used_notes']])}"
            )
            self.summary_label.config(text=summary_text)
        else:
            self.summary_label.config(text="Voice range analyzer not connected.")
