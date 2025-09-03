import os
import json
from datetime import datetime

class CustomExerciseBuilder:
    """Build and manage custom exercises"""
    
    def __init__(self):
        self.custom_exercises = {}
        self.load_custom_exercises()
    
    def create_exercise(self, name, notes, description=""):
        """Create new exercise"""
        self.custom_exercises[name] = {
            'notes': notes,
            'description': description,
            'created': datetime.now().isoformat()
        }
        self.save_custom_exercises()
        return True
    
    def load_custom_exercises(self):
        """Load exercises from file"""
        try:
            if os.path.exists('vocal_trainer_data/custom_exercises.json'):
                with open('vocal_trainer_data/custom_exercises.json', 'r') as f:
                    self.custom_exercises = json.load(f)
        except Exception:
            self.custom_exercises = {}
    
    def save_custom_exercises(self):
        """Save exercises to file"""
        os.makedirs('vocal_trainer_data', exist_ok=True)
        try:
            with open('vocal_trainer_data/custom_exercises.json', 'w') as f:
                json.dump(self.custom_exercises, f, indent=2)
        except Exception as e:
            print(f"Error saving exercises: {e}")
