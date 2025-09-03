"""
Audio capture using sounddevice
"""

import sounddevice as sd
import numpy as np
import threading
import queue
import time
from typing import Any, List, Dict

class AudioCapture:
    """Enhanced audio capture using sounddevice"""
    
    def __init__(self, callback, sample_rate=44100, chunk_size=4096, device=None):
        self.callback = callback
        self.sample_rate = sample_rate
        self.chunk_size = chunk_size
        self.device = device
        self.is_recording = False
        self.audio_queue = queue.Queue()
        self.stream = None
        self.processing_thread = None
        
    @staticmethod
    def get_audio_devices() -> List[Dict[str, Any]]:
        """Get list of available audio input devices"""
        try:
            devices: List[Dict[str, Any]] = sd.query_devices()
            input_devices = []
            
            for i, device in enumerate(devices):
                # Ensure keys exist and cast values
                max_input_channels = int(device.get('max_input_channels', 0))
                name = str(device.get('name', 'Unknown'))
                sample_rate = float(device.get('default_samplerate', 44100))
                hostapi = device.get('hostapi', 0)

                if device['max_input_channels'] > 0:
                    input_devices.append({
                        'index': i,
                        'name': device['name'],
                        'channels': device['max_input_channels'],
                        'sample_rate': device['default_samplerate'],
                        'hostapi': device['hostapi']
                    })
            
            return input_devices
            
        except Exception as e:
            print(f"Error getting audio devices: {e}")
            return []
    
    @staticmethod
    def get_default_device():
        """Get default input device"""
        try:
            return sd.query_devices(kind='input')
        except Exception as e:
            print(f"Error getting default device: {e}")
            return None
    
    def start_recording(self):
        """Start audio recording"""
        try:
            if self.is_recording:
                return True
                
            # Test if device/settings work
            try:
                sd.check_input_settings(
                    device=self.device,
                    channels=1,
                    samplerate=self.sample_rate,
                    dtype=np.int16
                )
            except sd.PortAudioError as e:
                print(f"Audio settings error: {e}")
                return False
            
            # Start the stream
            self.stream = sd.InputStream(
                device=self.device,
                channels=1,
                samplerate=self.sample_rate,
                blocksize=self.chunk_size,
                dtype=np.int16,
                callback=self._audio_callback
            )
            
            self.is_recording = True
            self.stream.start()
            print(f"Audio recording started - Device: {self.device}, Sample rate: {self.sample_rate}, Chunk size: {self.chunk_size}")
            
            # Start processing thread
            self.processing_thread = threading.Thread(target=self._process_audio_data)
            self.processing_thread.daemon = True
            self.processing_thread.start()
            
            return True
            
        except Exception as e:
            print(f"Recording error: {e}")
            return False
    
    def stop_recording(self):
        """Stop audio recording"""
        self.is_recording = False
        print("Audio recording stopped")
        
        if self.stream:
            try:
                self.stream.stop()
                self.stream.close()
            except Exception as e:
                print(f"Error stopping stream: {e}")
            self.stream = None
        
        # Wait for processing thread to finish
        if self.processing_thread and self.processing_thread.is_alive():
            self.processing_thread.join(timeout=1.0)
        
        # Clear any remaining audio data
        while not self.audio_queue.empty():
            try:
                self.audio_queue.get_nowait()
            except queue.Empty:
                break
    
    def _audio_callback(self, indata, frames, time, status):
        """Audio stream callback"""
        if status:
            print(f"Audio callback status: {status}")
        
        if self.is_recording and indata is not None:
            # Convert to int16 and flatten
            audio_data = indata.flatten().astype(np.int16)
            
            # Debug: Print audio data info
            max_amplitude = np.max(np.abs(audio_data)) if len(audio_data) > 0 else 0
            print(f"Audio data received: {len(audio_data)} samples, max amplitude: {max_amplitude}")
            
            # Put in queue for processing
            try:
                self.audio_queue.put_nowait(audio_data.copy())
            except queue.Full:
                print("Audio queue full, skipping frame")
                pass
    
    def _process_audio_data(self):
        """Process audio data in separate thread"""
        print("Audio processing thread started")
        while self.is_recording:
            try:
                # Get audio data with timeout
                audio_data = self.audio_queue.get(timeout=0.1)
                
                # Debug: Show we're processing audio
                if len(audio_data) > 0:
                    rms = np.sqrt(np.mean(audio_data.astype(np.float32) ** 2))
                    print(f"Processing audio chunk: {len(audio_data)} samples, RMS: {rms:.2f}")
                
                # Call the callback function
                if self.callback:
                    self.callback(audio_data)
                else:
                    print("Warning: No callback function set!")
                    
            except queue.Empty:
                continue
            except Exception as e:
                print(f"Audio processing error: {e}")
        print("Audio processing thread stopped")
    
    def get_device_info(self):
        """Get information about current device"""
        if self.device is not None:
            try:
                return sd.query_devices(self.device)
            except Exception as e:
                print(f"Error getting device info: {e}")
        return None
    
    def test_device(self, device_index=None, duration=1.0):
        """Test an audio device"""
        try:
            device = device_index if device_index is not None else self.device
            print(f"Testing audio device {device} for {duration} seconds...")
            
            # Record for specified duration
            recording = sd.rec(
                int(duration * self.sample_rate),
                samplerate=self.sample_rate,
                channels=1,
                device=device,
                dtype=np.int16
            )
            sd.wait()
            
            # Check if we got actual audio data
            max_amplitude = np.max(np.abs(recording))
            print(f"Device test complete - Max amplitude: {max_amplitude}")
            
            if max_amplitude > 100:  # Threshold for detecting audio
                return True, f"Device test successful - audio detected (max: {max_amplitude})"
            else:
                return False, f"Device test failed - no audio detected (max: {max_amplitude})"
                
        except Exception as e:
            print(f"Device test exception: {e}")
            return False, f"Device test failed: {e}"
    
    def get_audio_levels(self):
        """Get current audio level for VU meter"""
        if not self.is_recording or self.audio_queue.empty():
            return -60
        
        try:
            # Get most recent audio data without blocking
            audio_data = None
            while not self.audio_queue.empty():
                try:
                    audio_data = self.audio_queue.get_nowait()
                except queue.Empty:
                    break
            
            if audio_data is not None:
                # Calculate RMS level
                rms = np.sqrt(np.mean(audio_data.astype(np.float32) ** 2))
                # Convert to dB (with floor to avoid log(0))
                if rms > 0:
                    db = 20 * np.log10(rms / 32768.0)  # 16-bit max value
                    return max(-60, db)  # Floor at -60dB
            
        except Exception as e:
            print(f"Error getting audio levels: {e}")
        
        return -60  # Return minimum level if no audio