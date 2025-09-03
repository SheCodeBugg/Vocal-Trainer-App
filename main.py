#!/usr/bin/env python3
"""
Vocal Trainer Pro - Main Entry Point
"""

import sys
import tkinter as tk
from tkinter import messagebox
import traceback

# Debug output
print("Starting Vocal Trainer App...")
print("Debug mode enabled")

def check_dependencies():
    """Check for required packages"""
    print("Checking dependencies...")
    
    required_packages = {
        'numpy': 'numpy',
        'sounddevice': 'sounddevice',
        'matplotlib': 'matplotlib',
        'scipy': 'scipy'
    }
    
    missing_packages = []
    
    for package_name, import_name in required_packages.items():
        try:
            __import__(import_name)
            print(f"  ✓ {package_name} - OK")
        except ImportError:
            print(f"  ✗ {package_name} - MISSING")
            missing_packages.append(package_name)
    
    if missing_packages:
        error_msg = (
            f"Missing required packages: {', '.join(missing_packages)}\n\n"
            f"Please run: pip install {' '.join(missing_packages)}"
        )
        print(f"ERROR: {error_msg}")
        messagebox.showerror("Missing Dependencies", error_msg)
        return False
    
    print("All dependencies satisfied!")
    return True

def test_audio_system():
    """Test audio system before starting main app"""
    print("\n" + "="*50)
    print("Testing audio system...")
    
    try:
        from core.audio_capture import AudioCapture
        print("✓ AudioCapture imported successfully")
        
        # Test device enumeration
        devices = AudioCapture.get_audio_devices()
        print(f"Found {len(devices)} audio input devices:")
        
        if not devices:
            print("  WARNING: No audio input devices found!")
            return False
            
        for i, device in enumerate(devices):
            print(f"  {i}: {device['name']} ({device['channels']} channels)")
        
        # Test default device
        try:
            default = AudioCapture.get_default_device()
            if default:
                print(f"✓ Default input device found")
            else:
                print("WARNING: No default input device found!")
                return False
        except Exception as e:
            print(f"Warning: Could not query default device: {e}")
            # Continue anyway if we found devices above
        
        # Quick device test
        print("Testing default device for 1 second...")
        
        def dummy_callback(audio_data):
            pass
            
        capturer = AudioCapture(dummy_callback)
        success, message = capturer.test_device(duration=1.0)
        print(f"Device test result: {message}")
        
        if not success:
            print("WARNING: Audio device test failed!")
            return False
            
        print("✓ Audio system test passed!")
        return True
        
    except ImportError as e:
        print(f"✗ Failed to import AudioCapture: {e}")
        return False
    except Exception as e:
        print(f"✗ Audio system test failed: {e}")
        traceback.print_exc()
        return False

def main():
    """Main application entry point"""
    try:
        print("\n" + "="*50)
        print("VOCAL TRAINER PRO - STARTUP")
        print("="*50)
        
        # Check dependencies first
        if not check_dependencies():
            sys.exit(1)
        
        # Test audio system
        audio_ok = test_audio_system()
        if not audio_ok:
            response = messagebox.askyesno(
                "Audio Warning", 
                "Audio system test failed. Continue anyway?\n\n"
                "The app may not work properly without audio input."
            )
            if not response:
                sys.exit(1)
        
        print("\n" + "="*50)
        print("Starting main application...")
        
        # Import application after dependency check
        from ui.main_window import VocalTrainerApp
        print("✓ Main window imported successfully")
        
        # Create and run application
        print("Creating Tkinter root window...")
        root = tk.Tk()
        
        print("Creating VocalTrainerApp instance...")
        app = VocalTrainerApp(root)
        print("✓ VocalTrainerApp created successfully")
        
        # Handle window closing
        root.protocol("WM_DELETE_WINDOW", app.on_closing)
        
        # Center window
        root.update_idletasks()
        x = (root.winfo_screenwidth() - root.winfo_reqwidth()) // 2
        y = (root.winfo_screenheight() - root.winfo_reqheight()) // 2
        root.geometry(f"+{x}+{y}")
        
        print("Starting main event loop...")
        print("="*50)
        
        # Run the application
        root.mainloop()
        
    except ImportError as e:
        error_msg = f"Import error: {e}\n\nMake sure all files are in the correct locations."
        print(f"ERROR: {error_msg}")
        messagebox.showerror("Import Error", error_msg)
        sys.exit(1)
        
    except Exception as e:
        error_msg = f"Application error: {e}\n\n{traceback.format_exc()}"
        print(f"FATAL ERROR: {error_msg}")
        messagebox.showerror("Application Error", f"Application error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()