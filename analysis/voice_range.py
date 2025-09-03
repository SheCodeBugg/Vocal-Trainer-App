"""
Voice range analysis and tracking
"""

import numpy as np
from datetime import datetime
from core.note_converter import NoteConverter

class VoiceRangeAnalyzer:
    """Analyze and track vocal range over time"""
    
    def __init__(self):
        self.frequency_data = []
        self.session_start = datetime.now()
        self.last_update = datetime.now()
        self.min_freq = None
        self.max_freq = None
        self.stable_frequencies = []  # Frequencies held for reasonable duration
        
    def update_range(self, frequency, confidence=0.0, duration_threshold=0.5):
        """
        Update range analysis with new frequency data
        
        Args:
            frequency (float): Detected frequency in Hz
            confidence (float): Detection confidence (0-1)
            duration_threshold (float): Minimum duration to consider frequency stable
        """
        if frequency <= 0:
            return
            
        current_time = datetime.now()
        
        # Store frequency data with metadata
        freq_data = {
            'frequency': frequency,
            'timestamp': current_time,
            'confidence': confidence,
            'session_time': (current_time - self.session_start).total_seconds()
        }
        
        self.frequency_data.append(freq_data)
        
        # Update min/max if confidence is reasonable
        if confidence > 0.3:  # Only update with confident detections
            if self.min_freq is None or frequency < self.min_freq:
                self.min_freq = frequency
            if self.max_freq is None or frequency > self.max_freq:
                self.max_freq = frequency
        
        # Clean old data (keep last 300 points for performance)
        if len(self.frequency_data) > 300:
            self.frequency_data = self.frequency_data[-300:]
        
        self.last_update = current_time
    
    def get_current_range(self):
        """
        Get current vocal range
        
        Returns:
            tuple: (min_frequency, max_frequency) or (None, None)
        """
        return self.min_freq, self.max_freq
    
    def get_range_in_notes(self):
        """
        Get vocal range in musical notes
        
        Returns:
            dict: Range information with note names
        """
        if not self.min_freq or not self.max_freq:
            return None
            
        min_note, min_octave = NoteConverter.frequency_to_note(self.min_freq)
        max_note, max_octave = NoteConverter.frequency_to_note(self.max_freq)
        
        if not min_note or not max_note:
            return None
            
        # Calculate range in semitones
        range_semitones = 12 * np.log2(self.max_freq / self.min_freq)
        range_octaves = range_semitones / 12
        
        return {
            'min_note': f"{min_note}{min_octave}",
            'max_note': f"{max_note}{max_octave}",
            'min_frequency': self.min_freq,
            'max_frequency': self.max_freq,
            'range_semitones': range_semitones,
            'range_octaves': range_octaves,
            'data_points': len(self.frequency_data)
        }
    
    def get_frequency_distribution(self, bins=20):
        """
        Get frequency distribution for analysis
        
        Args:
            bins (int): Number of histogram bins
            
        Returns:
            dict: Histogram data
        """
        if len(self.frequency_data) < 2:
            return None
            
        frequencies = [d['frequency'] for d in self.frequency_data if d['confidence'] > 0.2]
        
        if not frequencies:
            return None
            
        hist, bin_edges = np.histogram(frequencies, bins=bins)
        bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2
        
        return {
            'frequencies': bin_centers.tolist(),
            'counts': hist.tolist(),
            'total_samples': len(frequencies)
        }
    
    def get_most_used_notes(self, top_n=5):
        """
        Get most frequently sung notes
        
        Args:
            top_n (int): Number of top notes to return
            
        Returns:
            list: List of (note, frequency, count) tuples
        """
        if len(self.frequency_data) < 2:
            return []
            
        # Group frequencies by nearest note
        note_counts = {}
        
        for data in self.frequency_data:
            if data['confidence'] > 0.3:  # Only confident detections
                note_name, octave = NoteConverter.frequency_to_note(data['frequency'])
                
                if note_name and octave is not None:
                    note = f"{note_name}{octave}"
                    if note not in note_counts:
                        note_counts[note] = {
                            'count': 0,
                            'frequencies': [],
                            'avg_frequency': 0
                        }
                    
                    note_counts[note]['count'] += 1
                    note_counts[note]['frequencies'].append(data['frequency'])
        
        # Calculate average frequencies and sort by count
        for note, data in note_counts.items():
            data['avg_frequency'] = np.mean(data['frequencies'])
        
        # Sort by count (most used first)
        sorted_notes = sorted(note_counts.items(), 
                             key=lambda x: x[1]['count'], 
                             reverse=True)
        
        return [(note, data['avg_frequency'], data['count']) 
                for note, data in sorted_notes[:top_n]]
    
    def get_stability_metrics(self):
        """
        Calculate vocal stability metrics
        
        Returns:
            dict: Stability analysis
        """
        if len(self.frequency_data) < 10:
            return None
            
        recent_data = self.frequency_data[-50:]  # Last 50 samples
        frequencies = [d['frequency'] for d in recent_data if d['confidence'] > 0.3]
        
        if len(frequencies) < 5:
            return None
            
        # Calculate metrics
        mean_freq = float(np.mean(frequencies))
        std_freq = float(np.std(frequencies))
        cv = (std_freq / mean_freq) * 100 if mean_freq > 0 else 0  # Coefficient of variation
        
        # Stability score (lower CV = more stable)
        stability_score = float(max(0, 100 - cv * 2))  # Scale CV to 0-100
        
        # Pitch drift (trend over time)
        if len(frequencies) > 10:
            x = np.arange(len(frequencies))
            drift_slope = np.polyfit(x, frequencies, 1)[0]
            drift_cents_per_second = abs(1200 * np.log2((mean_freq + drift_slope) / mean_freq))
        else:
            drift_cents_per_second = 0
        
        return {
            'mean_frequency': mean_freq,
            'frequency_std': std_freq,
            'coefficient_variation': cv,
            'stability_score': stability_score,
            'pitch_drift_cents_per_sec': drift_cents_per_second,
            'sample_count': len(frequencies)
        }
    
    def classify_voice_type(self):
        """
        Attempt to classify voice type based on range
        
        Returns:
            str: Estimated voice type classification
        """
        range_info = self.get_range_in_notes()
        
        if not range_info:
            return "Insufficient data"
            
        min_freq = range_info['min_frequency']
        max_freq = range_info['max_frequency']
        
        # Rough voice type classification (these are very approximate)
        voice_types = {
            'Bass': {'min': 80, 'max': 350},
            'Baritone': {'min': 100, 'max': 400},
            'Tenor': {'min': 130, 'max': 500},
            'Alto': {'min': 180, 'max': 700},
            'Mezzo-Soprano': {'min': 200, 'max': 800},
            'Soprano': {'min': 250, 'max': 1000}
        }
        
        possible_types = []
        
        for voice_type, freq_range in voice_types.items():
            # Check if detected range overlaps with voice type range
            if (min_freq <= freq_range['max'] and max_freq >= freq_range['min']):
                # Calculate overlap percentage
                overlap_min = max(min_freq, freq_range['min'])
                overlap_max = min(max_freq, freq_range['max'])
                overlap_size = overlap_max - overlap_min
                
                detected_range_size = max_freq - min_freq
                overlap_percentage = (overlap_size / detected_range_size) * 100
                
                possible_types.append((voice_type, overlap_percentage))
        
        if possible_types:
            # Return the type with highest overlap
            best_match = max(possible_types, key=lambda x: x[1])
            return f"{best_match[0]} ({best_match[1]:.0f}% match)"
        else:
            return "Unable to classify"
    
    def finalize_session(self):
        """
        Finalize current session and return comprehensive report
        
        Returns:
            dict: Complete session analysis
        """
        session_end = datetime.now()
        session_duration = (session_end - self.session_start).total_seconds()
        
        range_info = self.get_range_in_notes()
        stability = self.get_stability_metrics()
        distribution = self.get_frequency_distribution()
        top_notes = self.get_most_used_notes()
        voice_type = self.classify_voice_type()
        
        report = {
            'session_info': {
                'start_time': self.session_start.isoformat(),
                'end_time': session_end.isoformat(),
                'duration_seconds': session_duration,
                'total_samples': len(self.frequency_data)
            },
            'vocal_range': range_info,
            'stability_metrics': stability,
            'frequency_distribution': distribution,
            'most_used_notes': top_notes,
            'estimated_voice_type': voice_type
        }
        
        return report
    
    def reset_session(self):
        """Reset analyzer for new session"""
        self.frequency_data = []
        self.session_start = datetime.now()
        self.last_update = datetime.now()
        self.min_freq = None
        self.max_freq = None
        self.stable_frequencies = []