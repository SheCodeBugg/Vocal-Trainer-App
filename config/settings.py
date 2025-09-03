"""
Configuration management for Vocal Trainer Pro
"""

import json
import os
from pathlib import Path

class Settings:
    """Application settings manager"""
   
    DEFAULT_CONFIG = {
        "default_settings": {
            "sample_rate": 44100,
            "chunk_size": 4096,
            "default_tolerance": 20,
            "default_target": "A4",
            "auto_save": True
        },
        "pitch_detection": {
            "min_frequency": 80,
            "max_frequency": 800,
            "confidence_threshold": 0.3,
            "method": "autocorr"
        },
        "ui_preferences": {
            "theme": "default",
            "graph_update_rate": 100,
            "show_cents": True,
            "show_frequency": True,
            "use_sharps": True
        },
        "audio": {
            "input_device": None,
            "buffer_size": 4096,
            "channels": 1
        }
    }
    
    def __init__(self):
        self.config_dir = Path("vocal_trainer_data")
        self.config_file = self.config_dir / "config.json"
        self.config = self.load_config()

        # Core audio settings
        self.sample_rate: int = 44100   # Hz
        self.chunk_size: int = 1024     # Samples per frame

        
    def load_config(self):
        """Load configuration from file"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r') as f:
                    loaded_config = json.load(f)
                    # Merge with defaults
                    config = self.DEFAULT_CONFIG.copy()
                    for section, values in loaded_config.items():
                        if section in config:
                            config[section].update(values)
                        else:
                            config[section] = values
                    return config
        except Exception as e:
            print(f"Could not load config: {e}")
        
        return self.DEFAULT_CONFIG.copy()
    
    def save_config(self):
        """Save configuration to file"""
        try:
            self.config_dir.mkdir(exist_ok=True)
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
            return True
        except Exception as e:
            print(f"Could not save config: {e}")
            return False
    
    def get(self, section, key=None, default=None):
        """Get configuration value"""
        if key is None:
            return self.config.get(section, default)
        return self.config.get(section, {}).get(key, default)
    
    def set(self, section, key, value):
        """Set configuration value"""
        if section not in self.config:
            self.config[section] = {}
        self.config[section][key] = value
    
    def get_section(self, section):
        """Get entire configuration section"""
        return self.config.get(section, {})
    
    def update_section(self, section, values):
        """Update entire configuration section"""
        if section not in self.config:
            self.config[section] = {}
        self.config[section].update(values)