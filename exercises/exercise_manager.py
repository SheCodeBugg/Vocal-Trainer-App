"""
Exercise management and built-in exercises
"""

import time
from core.note_converter import NoteConverter

class ExerciseManager:
    """Manage vocal exercises and track progress"""
    
    SCALES = {
        'C Major': ['C4', 'D4', 'E4', 'F4', 'G4', 'A4', 'B4', 'C5'],
        'C Minor': ['C4', 'D4', 'Eb4', 'F4', 'G4', 'Ab4', 'Bb4', 'C5'],
        'Chromatic': ['C4', 'C#4', 'D4', 'D#4', 'E4', 'F4', 'F#4', 'G4', 'G#4', 'A4', 'A#4', 'B4', 'C5'],
        'Pentatonic': ['C4', 'D4', 'E4', 'G4', 'A4', 'C5'],
        'Blues Scale': ['C4', 'Eb4', 'F4', 'F#4', 'G4', 'Bb4', 'C5'],
        'Arpeggios C Major': ['C4', 'E4', 'G4', 'C5', 'G4', 'E4', 'C4'],
        'Arpeggios A Minor': ['A3', 'C4', 'E4', 'A4', 'E4', 'C4', 'A3'],
        'Fifths': ['C4', 'G4', 'D4', 'A4', 'E4', 'B4', 'F#4', 'C#5'],
        'Fourths': ['C4', 'F4', 'Bb4', 'Eb4', 'Ab4', 'Db4', 'Gb4', 'B4'],
        'Octaves': ['C4', 'C5', 'D4', 'D5', 'E4', 'E5', 'F4', 'F5']
    }
    
    EXERCISE_DESCRIPTIONS = {
        'C Major': 'Basic major scale in C - fundamental for pitch accuracy',
        'C Minor': 'Natural minor scale - introduces flat notes',
        'Chromatic': 'All 12 semitones - excellent for precision training',
        'Pentatonic': 'Five-note scale - common in many musical styles',
        'Blues Scale': 'Traditional blues scale with characteristic intervals',
        'Arpeggios C Major': 'Broken chord exercise for interval training',
        'Arpeggios A Minor': 'Minor arpeggio pattern',
        'Fifths': 'Circle of fifths progression',
        'Fourths': 'Circle of fourths progression',
        'Octaves': 'Octave jumps for range development'
    }
    
    def __init__(self):
        self.current_exercise = None
        self.current_exercise_name = ""
        self.current_note_index = 0
        self.exercise_results = []
        self.start_time = None
        self.note_start_time = None
        self.custom_exercises = {}
        
    def start_exercise(self, exercise_name):
        """
        Start a vocal exercise
        
        Args:
            exercise_name (str): Name of the exercise to start
            
        Returns:
            bool: True if exercise started successfully
        """
        # Check built-in exercises first
        if exercise_name in self.SCALES:
            self.current_exercise = self.SCALES[exercise_name].copy()
        elif exercise_name in self.custom_exercises:
            self.current_exercise = self.custom_exercises[exercise_name]['notes'].copy()
        else:
            return False
        
        self.current_exercise_name = exercise_name
        self.current_note_index = 0
        self.exercise_results = []
        self.start_time = time.time()
        self.note_start_time = time.time()
        
        return True
    
    def get_current_target_note(self):
        """
        Get current target note in the exercise
        
        Returns:
            str: Current target note (e.g., 'C4') or None
        """
        if (not self.current_exercise or 
            self.current_note_index >= len(self.current_exercise)):
            return None
        return self.current_exercise[self.current_note_index]
    
    def advance_to_next_note(self):
        """
        Advance to next note in exercise
        
        Returns:
            bool: True if there are more notes, False if exercise complete
        """
        if self.current_exercise and self.current_note_index < len(self.current_exercise) - 1:
            self.current_note_index += 1
            self.note_start_time = time.time()
            return True
        return False
    
    def record_result(self, was_correct, cents_off, confidence=0.0):
        """
        Record result for current note
        
        Args:
            was_correct (bool): Whether the note was sung correctly
            cents_off (float): Cents deviation from target
            confidence (float): Pitch detection confidence (0-1)
        """
        if self.current_exercise and self.note_start_time:
            note_duration = time.time() - self.note_start_time
            
            result = {
                'exercise': self.current_exercise_name,
                'note_index': self.current_note_index,
                'target_note': self.current_exercise[self.current_note_index],
                'correct': was_correct,
                'cents_off': cents_off,
                'confidence': confidence,
                'duration': note_duration,
                'timestamp': time.time() - self.start_time if self.start_time else 0
            }
            
            self.exercise_results.append(result)
    
    def get_exercise_summary(self):
        """
        Get summary statistics for current/completed exercise
        
        Returns:
            dict: Summary statistics or None if no results
        """
        if not self.exercise_results:
            return None
        
        correct_count = sum(1 for r in self.exercise_results if r['correct'])
        total_count = len(self.exercise_results)
        
        if total_count == 0:
            return None
        
        accuracy = (correct_count / total_count) * 100
        avg_cents_off = sum(abs(r['cents_off']) for r in self.exercise_results) / total_count
        avg_confidence = sum(r['confidence'] for r in self.exercise_results) / total_count
        total_duration = self.exercise_results[-1]['timestamp'] if self.exercise_results else 0
        
        # Calculate difficulty metrics
        max_cents_off = max(abs(r['cents_off']) for r in self.exercise_results)
        consistency = 100 - (float(np.std([abs(r['cents_off']) for r in self.exercise_results])) * 2)
        consistency = max(0.0, min(100.0, consistency))
        
        return {
            'exercise_name': self.current_exercise_name,
            'accuracy': accuracy,
            'correct_count': correct_count,
            'total_count': total_count,
            'avg_cents_off': avg_cents_off,
            'max_cents_off': max_cents_off,
            'avg_confidence': avg_confidence,
            'consistency': consistency,
            'duration': total_duration,
            'notes_per_minute': total_count / (total_duration / 60) if total_duration > 0 else 0,
            'results': self.exercise_results.copy()
        }
    
    def get_progress_percentage(self):
        """
        Get current progress percentage
        
        Returns:
            float: Progress percentage (0-100)
        """
        if not self.current_exercise:
            return 0
        
        return (self.current_note_index / len(self.current_exercise)) * 100
    
    def get_exercise_description(self, exercise_name):
        """
        Get description for an exercise
        
        Args:
            exercise_name (str): Exercise name
            
        Returns:
            str: Exercise description
        """
        if exercise_name in self.EXERCISE_DESCRIPTIONS:
            return self.EXERCISE_DESCRIPTIONS[exercise_name]
        elif exercise_name in self.custom_exercises:
            return self.custom_exercises[exercise_name].get('description', 'Custom exercise')
        else:
            return 'No description available'
    
    def add_custom_exercise(self, name, notes, description=''):
        """
        Add a custom exercise
        
        Args:
            name (str): Exercise name
            notes (list): List of note strings (e.g., ['C4', 'D4', 'E4'])
            description (str): Exercise description
            
        Returns:
            bool: True if added successfully
        """
        # Validate notes
        if not notes or not isinstance(notes, list):
            return False
        
        for note in notes:
            if not NoteConverter.is_valid_note(note):
                return False
        
        self.custom_exercises[name] = {
            'notes': notes.copy(),
            'description': description,
            'created': time.time()
        }
        
        return True
    
    def remove_custom_exercise(self, name):
        """
        Remove a custom exercise
        
        Args:
            name (str): Exercise name
            
        Returns:
            bool: True if removed successfully
        """
        if name in self.custom_exercises:
            del self.custom_exercises[name]
            return True
        return False
    
    def get_all_exercises(self):
        """
        Get all available exercises (built-in and custom)
        
        Returns:
            dict: Dictionary of all exercises
        """
        all_exercises = self.SCALES.copy()
        for name, exercise in self.custom_exercises.items():
            all_exercises[name] = exercise['notes']
        return all_exercises
    
    def stop_current_exercise(self):
        """Stop current exercise and return summary"""
        summary = self.get_exercise_summary() if self.exercise_results else None
        
        self.current_exercise = None
        self.current_exercise_name = ""
        self.current_note_index = 0
        self.start_time = None
        self.note_start_time = None
        
        return summary
    
    def is_exercise_active(self):
        """
        Check if an exercise is currently active
        
        Returns:
            bool: True if exercise is active
        """
        return self.current_exercise is not None
    
    def get_remaining_notes(self):
        """
        Get remaining notes in current exercise
        
        Returns:
            list: List of remaining note strings
        """
        if not self.current_exercise:
            return []
        
        return self.current_exercise[self.current_note_index + 1:]
    
    def restart_current_exercise(self):
        """
        Restart the current exercise from the beginning
        
        Returns:
            bool: True if restarted successfully
        """
        if not self.current_exercise_name:
            return False
        
        return self.start_exercise(self.current_exercise_name)

# Import numpy for std calculation
import numpy as np