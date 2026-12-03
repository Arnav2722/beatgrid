"""
Generate small synthetic test audio fixtures with beat-like transients.
Run once: python -m tests.generate_fixtures
"""
import os
import struct
import wave
import math
import random


def generate_beat_wav(path: str, bpm: float = 120.0, duration: float = 10.0, sample_rate: int = 44100):
    """
    Generate a WAV file with percussive-style beats at the given BPM.
    Each beat has a transient impulse followed by a decaying tone.
    This gives librosa beat_track enough signal to work with.
    """
    n_samples = int(sample_rate * duration)
    beat_interval = sample_rate * 60.0 / bpm  # samples per beat

    with wave.open(path, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)  # 16-bit
        wf.setframerate(sample_rate)

        for i in range(n_samples):
            # Base tone (sustained)
            tone = 8000 * math.sin(2 * math.pi * 440 * i / sample_rate)

            # Beat transient: sharp attack at each beat position
            phase = (i % beat_interval) / beat_interval
            if phase < 0.02:
                # Impulse / kick-like transient
                kick = 20000 * math.exp(-phase * 100) * math.sin(2 * math.pi * 80 * i / sample_rate)
            else:
                kick = 0

            sample = int(max(-32767, min(32767, tone + kick)))
            wf.writeframes(struct.pack("<h", sample))


if __name__ == "__main__":
    fixtures_dir = os.path.join(os.path.dirname(__file__), "fixtures")
    os.makedirs(fixtures_dir, exist_ok=True)

    generate_beat_wav(os.path.join(fixtures_dir, "test_120bpm.wav"), bpm=120.0, duration=15.0)
    generate_beat_wav(os.path.join(fixtures_dir, "test_128bpm.wav"), bpm=128.0, duration=15.0)
    generate_beat_wav(os.path.join(fixtures_dir, "test_90bpm.wav"), bpm=90.0, duration=15.0)
    print("Test fixtures generated.")
