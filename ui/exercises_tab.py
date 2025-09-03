import tkinter as tk
from tkinter import ttk

class ExercisesTab:
    """Exercises tab UI"""

    def __init__(self, parent, app):
        self.app = app
        self.frame = ttk.Frame(parent)

        # Title
        title = ttk.Label(self.frame, text="Exercises", font=("Arial", 16, "bold"))
        title.pack(pady=10)

        # Placeholder content
        desc = ttk.Label(self.frame, text="This is where exercises will go.", font=("Arial", 12))
        desc.pack(pady=5)
