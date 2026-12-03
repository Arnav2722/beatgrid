import pytest
from app.audio.compatibility import (
    bpm_compatibility,
    key_compatibility,
    energy_compatibility,
    score_pair,
    recommend_order,
)


def test_bpm_identical():
    assert bpm_compatibility(120.0, 120.0) == 100.0


def test_bpm_very_different():
    score = bpm_compatibility(60.0, 200.0)
    assert score < 50.0


def test_bpm_harmonic_double():
    # 120 and 60 are harmonically related
    score = bpm_compatibility(120.0, 60.0)
    assert score >= 80.0


def test_key_same():
    assert key_compatibility("C major", "C major") == 100.0


def test_key_adjacent_circle():
    score = key_compatibility("C major", "G major")
    assert score >= 80.0


def test_key_tritone():
    score = key_compatibility("C major", "F# major")
    assert score <= 20.0


def test_energy_identical():
    assert energy_compatibility(0.5, 0.5) == 100.0


def test_energy_very_different():
    score = energy_compatibility(0.0, 1.0)
    assert score == 0.0


def test_score_pair_returns_total():
    a = {"bpm": 120.0, "estimated_key": "C major", "energy_score": 0.6, "beat_positions": [0.5, 1.0, 1.5]}
    b = {"bpm": 122.0, "estimated_key": "G major", "energy_score": 0.65, "beat_positions": [0.5, 1.0, 1.5]}
    result = score_pair(a, b)
    assert 0 <= result["total"] <= 100
    assert "bpm" in result and "key" in result


def test_recommend_order_returns_all_songs():
    analyses = [
        {"song_id": 1, "bpm": 120.0, "estimated_key": "C major", "energy_score": 0.5, "beat_positions": []},
        {"song_id": 2, "bpm": 125.0, "estimated_key": "G major", "energy_score": 0.6, "beat_positions": []},
        {"song_id": 3, "bpm": 118.0, "estimated_key": "F major", "energy_score": 0.55, "beat_positions": []},
    ]
    result = recommend_order(analyses)
    assert len(result["order"]) == 3
    assert set(result["order"]) == {1, 2, 3}
    assert 0 <= result["score"] <= 100
    assert len(result["all_permutations"]) == 6


def test_recommend_order_two_songs():
    analyses = [
        {"song_id": 10, "bpm": 120.0, "estimated_key": "C major", "energy_score": 0.5, "beat_positions": []},
        {"song_id": 11, "bpm": 122.0, "estimated_key": "G major", "energy_score": 0.55, "beat_positions": []},
    ]
    result = recommend_order(analyses)
    assert len(result["order"]) == 2
    assert set(result["order"]) == {10, 11}
    assert 0 <= result["score"] <= 100
    assert len(result["all_permutations"]) == 2  # 2! = 2 permutations
