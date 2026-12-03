"""
Module A, B, C — Audio Analyzer
Implements BPM detection, musical key estimation, and energy analysis
using Librosa.
"""
from __future__ import annotations

import os
import json
import warnings
from dataclasses import dataclass, field
from typing import List, Optional

import numpy as np
import librosa

warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", category=FutureWarning)

# ---------------------------------------------------------------------------
# Krumhansl-Schmuckler key profiles
# ---------------------------------------------------------------------------
_KS_MAJOR = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09,
                       2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
_KS_MINOR = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53,
                       2.54, 4.75, 3.98, 2.69, 3.34, 3.17])

_NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F",
               "F#", "G", "G#", "A", "A#", "B"]


def _ks_key(chroma_mean: np.ndarray) -> tuple[str, float]:
    """
    Estimate musical key from mean chroma vector using
    Krumhansl-Schmuckler correlation method.
    Returns (key_string, confidence_0_to_1).
    """
    best_score = -np.inf
    best_key = "C major"

    for root in range(12):
        rotated = np.roll(chroma_mean, -root)

        major_corr = float(np.corrcoef(rotated, _KS_MAJOR)[0, 1])
        minor_corr = float(np.corrcoef(rotated, _KS_MINOR)[0, 1])

        if major_corr > best_score:
            best_score = major_corr
            best_key = f"{_NOTE_NAMES[root]} major"
        if minor_corr > best_score:
            best_score = minor_corr
            best_key = f"{_NOTE_NAMES[root]} minor"

    # Normalize correlation (-1..1) to a 0..1 confidence
    confidence = (best_score + 1) / 2
    return best_key, round(confidence, 3)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def load_audio(path: str, sr: int = 22050) -> tuple[np.ndarray, int]:
    """Load an audio file into a mono numpy array."""
    y, actual_sr = librosa.load(path, sr=sr, mono=True, duration=300)  # cap at 5 min
    return y, actual_sr


def detect_bpm(y: np.ndarray, sr: int) -> tuple[float, List[float]]:
    """
    Detect tempo and beat timestamps.
    Returns (bpm, beat_timestamps_seconds).
    """
    tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr, units="frames")
    # tempo can be a 1-element array in newer librosa
    bpm = float(np.atleast_1d(tempo)[0])
    beat_times = librosa.frames_to_time(beat_frames, sr=sr).tolist()
    # Cap to 500 entries to control DB size
    return round(bpm, 2), beat_times[:500]


def estimate_key(y: np.ndarray, sr: int) -> tuple[str, float]:
    """Estimate musical key using chroma features and K-S profiles."""
    chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
    chroma_mean = np.mean(chroma, axis=1)
    return _ks_key(chroma_mean)


def compute_energy(y: np.ndarray, sr: int) -> tuple[float, List[float]]:
    """
    Compute RMS energy.
    Returns (mean_energy_normalized_0_to_1, energy_curve_sampled).
    """
    rms = librosa.feature.rms(y=y)[0]
    mean_rms = float(np.mean(rms))
    max_rms = float(np.max(rms)) if np.max(rms) > 0 else 1.0
    normalized = mean_rms / max_rms

    # Downsample curve to ~100 points for storage
    if len(rms) > 100:
        indices = np.linspace(0, len(rms) - 1, 100, dtype=int)
        curve = (rms[indices] / max_rms).tolist()
    else:
        curve = (rms / max_rms).tolist()

    return round(float(normalized), 4), [round(v, 4) for v in curve]


def analyze_song(path: str) -> dict:
    """
    Full analysis pipeline for a single audio file.
    Returns a dict with all analysis results.
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"Audio file not found: {path}")

    y, sr = load_audio(path)
    duration = float(librosa.get_duration(y=y, sr=sr))

    bpm, beat_positions = detect_bpm(y, sr)
    estimated_key, key_confidence = estimate_key(y, sr)
    energy_score, energy_curve = compute_energy(y, sr)

    return {
        "bpm": bpm,
        "estimated_key": estimated_key,
        "energy_score": energy_score,
        "beat_positions": beat_positions,
        "duration": round(duration, 2),
        "sample_rate": sr,
        "metadata": {
            "key_confidence": key_confidence,
            "energy_curve": energy_curve,
            "beat_count": len(beat_positions),
        },
    }
