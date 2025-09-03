"""
Note and frequency conversion utilities
"""

import math

class NoteConverter:
    """Enhanced note conversion with musical theory support"""
    
    NOTE_NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
    NOTE_NAMES_FLAT = ['C', 'Db', 'D', 'Eb', 'E', 'F', 'Gb', 'G', 'Ab', 'A', 'Bb', 'B']
    
    ENHARMONIC_EQUIVALENTS = {
        'C#': 'Db', 'D#': 'Eb', 'F#': 'Gb', 'G#': 'Ab', 'A#': 'Bb'
    }
    
    INTERVAL_NAMES = {
        0: "Unison", 1: "Minor 2nd", 2: "Major 2nd", 3: "Minor 3rd",
        4: "Major 3rd", 5: "Perfect 4th", 6: "Tritone", 7: "Perfect 5th",
        8: "Minor 6th", 9: "Major 6th", 10: "Minor 7th", 11: "Major 7th", 12: "Octave"
    }
    
    @staticmethod
    def frequency_to_note(frequency, use_sharps=True):
        """
        Convert frequency to note name and octave
        
        Args:
            frequency (float): Frequency in Hz
            use_sharps (bool): Use sharps (#) instead of flats (b)
            
        Returns:
            tuple: (note_name, octave) or (None, None) if invalid
        """
        if frequency <= 0:
            return None, None
        
        try:
            # A4 = 440 Hz is our reference
            a4_freq = 440.0
            
            # Calculate semitones from A4
            semitones_from_a4 = 12 * math.log2(frequency / a4_freq)
            
            # Calculate note number (C0 = 0)
            note_number = round(semitones_from_a4) + 9 + (4 * 12)  # A4 is note 57
            
            if note_number < 0:
                return None, None
                
            octave = note_number // 12
            note_index = note_number % 12
            
            # Get note name
            if use_sharps:
                note_name = NoteConverter.NOTE_NAMES[note_index]
            else:
                note_name = NoteConverter.NOTE_NAMES_FLAT[note_index]
            
            return note_name, octave
            
        except (ValueError, OverflowError):
            return None, None
    
    @staticmethod
    def note_to_frequency(note_name, octave):
        """
        Convert note name and octave to frequency
        
        Args:
            note_name (str): Note name (e.g., 'C', 'C#', 'Db')
            octave (int): Octave number
            
        Returns:
            float: Frequency in Hz, or None if invalid
        """
        try:
            # Handle both sharps and flats
            if note_name in NoteConverter.ENHARMONIC_EQUIVALENTS.values():
                # Convert flat to sharp for lookup
                for sharp, flat in NoteConverter.ENHARMONIC_EQUIVALENTS.items():
                    if note_name == flat:
                        note_name = sharp
                        break
            
            if note_name not in NoteConverter.NOTE_NAMES:
                return None
            
            note_index = NoteConverter.NOTE_NAMES.index(note_name)
            note_number = note_index + (octave * 12)
            
            # A4 is note number 57 (9 + 4*12)
            a4_note_number = 9 + (4 * 12)
            semitones_from_a4 = note_number - a4_note_number
            
            # Calculate frequency
            frequency = 440.0 * (2 ** (semitones_from_a4 / 12))
            
            return frequency
            
        except (ValueError, TypeError):
            return None
    
    @staticmethod
    def get_cents_difference(freq1, freq2):
        """
        Calculate difference in cents between two frequencies
        
        Args:
            freq1 (float): First frequency (actual)
            freq2 (float): Second frequency (target)
            
        Returns:
            float: Difference in cents (positive = sharp, negative = flat)
        """
        if freq1 <= 0 or freq2 <= 0:
            return 0
        
        try:
            return 1200 * math.log2(freq1 / freq2)
        except (ValueError, ZeroDivisionError):
            return 0
    
    @staticmethod
    def get_interval_name(note1, note2):
        """
        Get interval name between two notes
        
        Args:
            note1 (str): First note (e.g., 'C4')
            note2 (str): Second note (e.g., 'E4')
            
        Returns:
            str: Interval name
        """
        try:
            # Parse notes
            note1_name, octave1 = note1[:-1], int(note1[-1])
            note2_name, octave2 = note2[:-1], int(note2[-1])
            
            # Convert to semitones
            freq1 = NoteConverter.note_to_frequency(note1_name, octave1)
            freq2 = NoteConverter.note_to_frequency(note2_name, octave2)
            
            if not freq1 or not freq2:
                return "Unknown"
            
            # Calculate semitone difference
            semitones = round(12 * math.log2(freq2 / freq1))
            semitones = abs(semitones) % 12
            
            return NoteConverter.INTERVAL_NAMES.get(semitones, "Unknown")
            
        except (ValueError, TypeError, IndexError):
            return "Unknown"
    
    @staticmethod
    def get_note_number(note_name, octave):
        """
        Get MIDI note number for a note
        
        Args:
            note_name (str): Note name
            octave (int): Octave number
            
        Returns:
            int: MIDI note number (C4 = 60)
        """
        try:
            # Handle enharmonic equivalents
            if note_name in NoteConverter.ENHARMONIC_EQUIVALENTS.values():
                for sharp, flat in NoteConverter.ENHARMONIC_EQUIVALENTS.items():
                    if note_name == flat:
                        note_name = sharp
                        break
            
            if note_name not in NoteConverter.NOTE_NAMES:
                return None
            
            note_index = NoteConverter.NOTE_NAMES.index(note_name)
            # MIDI note number: C4 = 60
            return note_index + (octave + 1) * 12
            
        except (ValueError, TypeError):
            return None
    
    @staticmethod
    def note_number_to_note(note_number):
        """
        Convert MIDI note number to note name and octave
        
        Args:
            note_number (int): MIDI note number
            
        Returns:
            tuple: (note_name, octave)
        """
        try:
            octave = (note_number // 12) - 1
            note_index = note_number % 12
            note_name = NoteConverter.NOTE_NAMES[note_index]
            return note_name, octave
            
        except (ValueError, TypeError, IndexError):
            return None, None
    
    @staticmethod
    def get_scale_notes(root_note, scale_type='major'):
        """
        Get notes in a scale
        
        Args:
            root_note (str): Root note (e.g., 'C4')
            scale_type (str): Scale type ('major', 'minor', 'chromatic', etc.)
            
        Returns:
            list: List of note names in the scale
        """
        scales = {
            'major': [0, 2, 4, 5, 7, 9, 11, 12],
            'minor': [0, 2, 3, 5, 7, 8, 10, 12],
            'chromatic': list(range(13)),
            'pentatonic': [0, 2, 4, 7, 9, 12],
            'blues': [0, 3, 5, 6, 7, 10, 12]
        }
        
        if scale_type not in scales:
            return []
        
        try:
            root_name, octave = root_note[:-1], int(root_note[-1])
            root_freq = NoteConverter.note_to_frequency(root_name, octave)
            
            if not root_freq:
                return []
            
            scale_notes = []
            for interval in scales[scale_type]:
                # Calculate frequency for this interval
                freq = root_freq * (2 ** (interval / 12))
                note_name, note_octave = NoteConverter.frequency_to_note(freq)
                
                if note_name and note_octave is not None:
                    scale_notes.append(f"{note_name}{note_octave}")
            
            return scale_notes
            
        except (ValueError, TypeError, IndexError):
            return []
    
    @staticmethod
    def is_valid_note(note_string):
        """
        Check if a note string is valid
        
        Args:
            note_string (str): Note string (e.g., 'C4', 'F#3')
            
        Returns:
            bool: True if valid
        """
        try:
            if len(note_string) < 2:
                return False
            
            note_name = note_string[:-1]
            octave = int(note_string[-1])
            
            # Check if note name is valid
            valid_names = (NoteConverter.NOTE_NAMES + 
                          list(NoteConverter.ENHARMONIC_EQUIVALENTS.values()))
            
            return (note_name in valid_names and 
                    0 <= octave <= 9 and
                    NoteConverter.note_to_frequency(note_name, octave) is not None)
            
        except (ValueError, TypeError, IndexError):
            return False
    
    @staticmethod
    def transpose_note(note_string, semitones):
        """
        Transpose a note by a number of semitones
        
        Args:
            note_string (str): Original note (e.g., 'C4')
            semitones (int): Number of semitones to transpose
            
        Returns:
            str: Transposed note string
        """
        try:
            note_name, octave = note_string[:-1], int(note_string[-1])
            freq = NoteConverter.note_to_frequency(note_name, octave)
            
            if not freq:
                return None
            
            # Calculate new frequency
            new_freq = freq * (2 ** (semitones / 12))
            new_note_name, new_octave = NoteConverter.frequency_to_note(new_freq)
            
            if new_note_name and new_octave is not None:
                return f"{new_note_name}{new_octave}"
            
            return None
            
        except (ValueError, TypeError, IndexError):
            return None