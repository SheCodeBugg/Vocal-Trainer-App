# Vocal Trainer App

A desktop app for singing practice, built with Python and Tkinter. It listens through the microphone, shows the note you're singing, and tracks your vocal range.

> **Status: work in progress.** Live pitch detection and range tracking work. The Exercises tab is still a placeholder.

## What's in the code

- **Audio capture** from the microphone (`core/audio_capture.py`)
- **Pitch detection** by normalized autocorrelation, from about 70 to 1,100 Hz (`core/pitch_detector.py`)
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

- [ ] Connect the exercises to the Exercises tab
- [ ] Add a screenshot

## License

[MIT](LICENSE)
