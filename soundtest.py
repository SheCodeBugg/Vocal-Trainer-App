import sounddevice as sd
import soundfile as sf

filename = "test.wav"
duration = 3  # seconds
samplerate = 44100

print("Recording...")
audio = sd.rec(int(duration * samplerate), samplerate=samplerate, channels=1)
sd.wait()  # wait until recording is done
print("Recording finished.")

# Save to file
sf.write(filename, audio, samplerate)

# Play back
print("Playing back...")
data, fs = sf.read(filename)
sd.play(data, fs)
sd.wait()
print("Done.")
