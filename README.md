# Vocal Trainer App

A desktop app for singing practice, built with Python and Tkinter. It is designed to listen through the microphone, show the pitch you're singing, and track your vocal range.

> **Status: work in progress.** The app doesn't start yet: `ui/main_window.py` imports `core/pitch_detector.py`, which isn't in this repo.

## What's in the code

- **Audio capture** from the microphone (`core/audio_capture.py`)
- **Note conversion** between frequencies and notes, plus scales and transposing (`core/note_converter.py`)
- **Voice range analysis**: range, stability, most-used notes (`analysis/voice_range.py`)
- **Exercises**: scales, arpeggios, fifths, fourths, octaves (`exercises/exercise_manager.py`)
- **Tabs** for practice, exercises (placeholder), analytics, and settings (`ui/`)

## Built with

Python, Tkinter, NumPy, SciPy, Matplotlib, sounddevice

## Setup

```bash
pip install -r requirements.txt
python main.py
```

To check your microphone on its own, run `pip install soundfile`, then `python soundtest.py`. It records 3 seconds and plays them back.

## To do

- [ ] Add `core/pitch_detector.py`
- [ ] Connect the exercises to the Exercises tab
- [ ] Add a screenshot

## License

[MIT](LICENSE)
