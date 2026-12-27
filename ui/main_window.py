"""
Main application window and UI coordination
"""

import tkinter as tk
from tkinter import ttk, messagebox

# Core and configuration imports
from config.settings import Settings
from core.audio_capture import AudioCapture
from core.pitch_detector import PitchDetector

# UI components
from ui.practice_tab import PracticeTab
from ui.exercises_tab import ExercisesTab
from ui.analytics_tab import AnalyticsTab
from ui.settings_tab import SettingsTab

# Analysis and exercises
from analysis.voice_range import VoiceRangeAnalyzer
from exercises.exercise_manager import ExerciseManager


class VocalTrainerApp:
    """Main Vocal Trainer Application"""

    def __init__(self, root: tk.Tk):
        print("Initializing VocalTrainerApp...")
        
        # ---- Window Setup ----
        self.root = root
        self.root.title("Vocal Trainer Pro")
        self.root.geometry("1200x800")

        # ---- Core Components ----
        print("Setting up core components...")
        self.settings = Settings()

        # Use consistent chunk size for both audio capture and pitch detection
        chunk_size = 4096  # Fixed: matching chunk sizes
        print(f"Using chunk size: {chunk_size}")

        self.pitch_detector = PitchDetector(
            method="autocorr",  # Fixed: was "autocorrelation"
            chunk_size=chunk_size,  # Fixed: explicit chunk size
            sample_rate=44100  # Explicit sample rate
        )
        print("✓ Pitch detector created")

        self.voice_range_analyzer = VoiceRangeAnalyzer()
        self.exercise_manager = ExerciseManager()

        self.audio_capture = AudioCapture(
            callback=self.on_audio_data,
            sample_rate=44100,  # Explicit sample rate
            chunk_size=chunk_size,  # Fixed: matching chunk size
        )
        print("✓ Audio capture created")

        # ---- State ----
        self.is_recording = False
        self.current_frequency = None
        self.current_note = None
        self.current_octave = None

        # ---- UI Setup ----
        print("Setting up UI tabs...")
        self.setup_ui_tabs()
        print("✓ VocalTrainerApp initialization complete")

        # ---- Close Handling ----
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    # -----------------------------
    # UI Tabs
    # -----------------------------
    def setup_ui_tabs(self):
        """Create and pack the tabbed interface"""
        self.tab_control = ttk.Notebook(self.root)

        # Initialize tabs
        self.practice_tab = PracticeTab(self.tab_control, self)
        self.exercises_tab = ExercisesTab(self.tab_control, self)
        self.analytics_tab = AnalyticsTab(self.tab_control, self.voice_range_analyzer)
        self.settings_tab = SettingsTab(self.tab_control, self)

        # Add tabs to notebook
        self.tab_control.add(self.practice_tab.frame, text="Practice")
        self.tab_control.add(self.exercises_tab.frame, text="Exercises")
        self.tab_control.add(self.analytics_tab.frame, text="Analytics")
        self.tab_control.add(self.settings_tab.frame, text="Settings")

        self.tab_control.pack(expand=1, fill="both")

    # -----------------------------
    # Audio Callback - FIXED VERSION
    # -----------------------------
    def on_audio_data(self, audio_array):
        """Process audio from AudioCapture"""
        print(f"Callback: received {len(audio_array)} samples, max: {max(abs(audio_array)) if len(audio_array) > 0 else 0}")
        
        # Detect pitch
        frequency = self.pitch_detector.detect_pitch(audio_array)
        print(f"Detected frequency: {frequency}")
        
        if not frequency:
            print("No frequency detected")
            return

        # Update state
        self.current_frequency = frequency
        note_name, octave = self.pitch_detector.frequency_to_note(frequency)
        self.current_note = note_name
        self.current_octave = octave

        print(f"✓ Note detected: {note_name}{octave} ({frequency:.2f} Hz)")

        # Update range tracking
        try:
            self.voice_range_analyzer.update_range(frequency, confidence=0.9)
        except Exception as e:
            print(f"Voice range update error: {e}")

        # Update UI safely (Tkinter main thread)
        try:
            self.root.after(
                0, self.practice_tab.update_pitch_display, frequency, note_name, octave
            )
        except Exception as e:
            print(f"UI update error: {e}")

    # -----------------------------
    # Recording Controls
    # -----------------------------
    def start_recording(self):
        """Start audio capture"""
        print("Starting recording...")
        if not self.is_recording:
            if self.audio_capture.start_recording():
                self.is_recording = True
                print("[INFO] Recording started successfully.")
                return True
            else:
                print("[ERROR] Failed to start recording.")
                return False
        else:
            print("[INFO] Already recording.")
            return True

    def stop_recording(self):
        """Stop audio capture"""
        print("Stopping recording...")
        if self.is_recording:
            self.audio_capture.stop_recording()
            self.is_recording = False
            print("[INFO] Recording stopped.")
        else:
            print("[INFO] Not currently recording.")

    # -----------------------------
    # Graceful Shutdown
    # -----------------------------
    def on_closing(self):
        """Graceful shutdown"""
        if messagebox.askokcancel("Quit", "Do you want to quit?"):
            print("Shutting down application...")
            self.stop_recording()
            self.root.destroy()