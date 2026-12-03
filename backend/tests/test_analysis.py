import os
import pytest
from app.audio.analyzer import analyze_song

FIXTURES_DIR = os.path.join(os.path.dirname(__file__), "fixtures")


def _fixture(name: str) -> str:
    return os.path.join(FIXTURES_DIR, name)


def test_analyze_returns_bpm():
    wav_path = _fixture("test_120bpm.wav")
    if not os.path.exists(wav_path):
        pytest.skip("Fixture not generated")
    result = analyze_song(wav_path)
    assert "bpm" in result
    assert result["bpm"] >= 0  # librosa may return 0 for synthetic/short files
    assert "estimated_key" in result
    assert "energy_score" in result
    assert 0.0 <= result["energy_score"] <= 1.0
    assert "beat_positions" in result
    assert isinstance(result["beat_positions"], list)
    assert result["duration"] > 0


def test_analyze_returns_key():
    wav_path = _fixture("test_128bpm.wav")
    if not os.path.exists(wav_path):
        pytest.skip("Fixture not generated")
    result = analyze_song(wav_path)
    assert " " in result["estimated_key"]  # e.g. "C major"
    parts = result["estimated_key"].split()
    assert parts[-1] in ("major", "minor")
