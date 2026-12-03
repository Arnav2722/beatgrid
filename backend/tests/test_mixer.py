import os
import pytest
from app.audio.mixer import (
    equal_power_crossfade,
    normalize_loudness,
    generate_mix,
    time_stretch_segment,
)
from pydub import AudioSegment
from pydub.generators import Sine

FIXTURES_DIR = os.path.join(os.path.dirname(__file__), "fixtures")


def _make_segment(freq=440, duration_ms=10000) -> AudioSegment:
    return Sine(freq).to_audio_segment(duration=duration_ms).set_channels(2).set_frame_rate(44100)


def test_crossfade_produces_output():
    seg_a = _make_segment(440, 8000)
    seg_b = _make_segment(550, 8000)
    result = equal_power_crossfade(seg_a, seg_b, 2000)
    assert len(result) > 0
    # Result should be shorter than sum (crossfade overlaps)
    assert len(result) < len(seg_a) + len(seg_b)


def test_normalize_loudness():
    seg = _make_segment(440, 5000)
    normalized = normalize_loudness(seg, target_dbfs=-14.0)
    assert normalized.dBFS < 0  # still negative dBFS
    assert len(normalized) == len(seg)


def test_time_stretch_no_change():
    seg = _make_segment(440, 5000)
    result = time_stretch_segment(seg, 1.0)
    assert abs(len(result) - len(seg)) < 100  # essentially same length


def test_generate_mix_produces_file():
    wav_a = os.path.join(FIXTURES_DIR, "test_120bpm.wav")
    wav_b = os.path.join(FIXTURES_DIR, "test_128bpm.wav")
    wav_c = os.path.join(FIXTURES_DIR, "test_90bpm.wav")
    for p in [wav_a, wav_b, wav_c]:
        if not os.path.exists(p):
            pytest.skip("Fixtures not generated")

    analyses = [
        {
            "song_id": 1, "bpm": 120.0, "estimated_key": "C major",
            "energy_score": 0.5, "beat_positions": [0.5 * i for i in range(30)],
            "file_path": wav_a, "duration": 15.0, "metadata": {"energy_curve": [0.5] * 100},
        },
        {
            "song_id": 2, "bpm": 128.0, "estimated_key": "G major",
            "energy_score": 0.6, "beat_positions": [0.47 * i for i in range(32)],
            "file_path": wav_b, "duration": 15.0, "metadata": {"energy_curve": [0.6] * 100},
        },
        {
            "song_id": 3, "bpm": 90.0, "estimated_key": "F major",
            "energy_score": 0.4, "beat_positions": [0.67 * i for i in range(22)],
            "file_path": wav_c, "duration": 15.0, "metadata": {"energy_curve": [0.4] * 100},
        },
    ]

    # Use short segments to keep test fast
    from unittest.mock import patch
    import app.audio.mixer as mixer_module

    original_config = mixer_module.STYLE_CONFIG.copy()
    mixer_module.STYLE_CONFIG["smooth"]["segment_duration_sec"] = 8
    mixer_module.STYLE_CONFIG["smooth"]["crossfade_ms"] = 2000

    try:
        result = generate_mix(analyses, "smooth")
        assert os.path.exists(result["output_path"])
        assert result["duration"] > 0
        assert len(result["transitions"]) == 2
    finally:
        mixer_module.STYLE_CONFIG = original_config
        # Cleanup
        try:
            os.remove(result["output_path"])
            if "output_path_wav" in result:
                os.remove(result["output_path_wav"])
        except Exception:
            pass
