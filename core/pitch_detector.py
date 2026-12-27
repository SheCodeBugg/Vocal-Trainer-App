"""
Pitch detection for singing.

Finds the pitch of a short chunk of audio with autocorrelation: the chunk is
compared with delayed copies of itself, and the delay where it lines up again
is one cycle of the note. The comparison is normalized (the McLeod Pitch
Method), so the match strength runs from about 0 (noise) to 1 (a clear note).
"""

import numpy as np

from core.note_converter import NoteConverter


class PitchDetector:
    """Detect the pitch of a single voice"""

    # A later match must beat the first good one by this much to replace it.
    # This stops the detector from reporting a note an octave too low.
    PEAK_RATIO = 0.9

    def __init__(self, method="autocorr", chunk_size=4096, sample_rate=44100,
                 min_frequency=70.0, max_frequency=1100.0,
                 confidence_threshold=0.7, silence_threshold=0.003):
        """
        Args:
            method (str): Detection method. Only "autocorr" is supported
            chunk_size (int): Samples analyzed at a time
            sample_rate (int): Samples per second
            min_frequency (float): Lowest pitch to report, in Hz
            max_frequency (float): Highest pitch to report, in Hz
            confidence_threshold (float): Weakest match to accept (0-1)
            silence_threshold (float): Volume (RMS, 0-1) treated as silence
        """
        if method != "autocorr":
            raise ValueError(f"Unknown pitch detection method: {method}")

        self.method = method
        self.chunk_size = chunk_size
        self.sample_rate = sample_rate
        self.min_frequency = min_frequency
        self.max_frequency = max_frequency
        self.confidence_threshold = confidence_threshold
        self.silence_threshold = silence_threshold
        self.confidence = 0.0  # Match strength of the last chunk

    def detect_pitch(self, audio_data):
        """
        Detect the pitch of a chunk of audio

        Args:
            audio_data (np.ndarray): Mono samples, as int16 or as floats
                from -1 to 1

        Returns:
            float: Pitch in Hz, or None if there is no clear note
        """
        self.confidence = 0.0

        samples = np.asarray(audio_data).flatten()[-self.chunk_size:]
        if np.issubdtype(samples.dtype, np.integer):
            samples = samples / 32768.0
        samples = samples.astype(np.float64)

        # The chunk has to hold at least two cycles of the lowest note
        max_lag = int(self.sample_rate / self.min_frequency) + 2
        if len(samples) < 2 * max_lag:
            return None

        samples = samples - np.mean(samples)
        if np.sqrt(np.mean(samples ** 2)) < self.silence_threshold:
            return None

        match = self._match_by_lag(samples, max_lag)
        lag = self._find_period(match)
        if lag is None:
            return None

        lag, self.confidence = self._refine_peak(match, lag)
        frequency = self.sample_rate / lag

        if self.confidence < self.confidence_threshold:
            return None
        if not self.min_frequency <= frequency <= self.max_frequency:
            return None
        return float(frequency)

    @staticmethod
    def frequency_to_note(frequency, use_sharps=True):
        """Convert a frequency to (note_name, octave)"""
        return NoteConverter.frequency_to_note(frequency, use_sharps)

    @staticmethod
    def _match_by_lag(samples, max_lag):
        """Score how well the audio matches itself at each delay (-1 to 1)"""
        n = len(samples)

        # Autocorrelation through the FFT, zero-padded so it doesn't wrap
        spectrum = np.fft.rfft(samples, 2 * n)
        correlation = np.fft.irfft(np.abs(spectrum) ** 2)[:max_lag + 1]

        # Energy of the two overlapping parts at each delay
        total = np.concatenate(([0.0], np.cumsum(samples ** 2)))
        lags = np.arange(max_lag + 1)
        energy = total[n - lags] + (total[n] - total[lags])

        return 2 * correlation / np.maximum(energy, 1e-12)

    def _find_period(self, match):
        """Return the delay of the first strong peak, or None"""
        # Skip the peak at delay 0, where the audio always matches itself
        below_zero = np.flatnonzero(match < 0)
        if len(below_zero) == 0:
            return None
        start = max(below_zero[0], 1)

        middle = match[start:-1]
        is_peak = (middle > match[start - 1:-2]) & (middle >= match[start + 1:])
        peaks = np.flatnonzero(is_peak & (middle > 0)) + start
        if len(peaks) == 0:
            return None

        strong = peaks[match[peaks] >= self.PEAK_RATIO * match[peaks].max()]
        return int(strong[0])

    @staticmethod
    def _refine_peak(match, lag):
        """Fit a curve through the peak to find it between two samples"""
        left, center, right = match[lag - 1:lag + 2]
        curve = left - 2 * center + right
        if curve == 0:
            return float(lag), float(center)
        shift = 0.5 * (left - right) / curve
        height = center - 0.25 * (left - right) * shift
        return lag + shift, float(min(height, 1.0))
