from app.audio.analyzer import analyze_song


def analyze_song_file(file_path: str) -> dict:
    """
    Wrapper around the audio analyzer.
    Returns a dict with: bpm, estimated_key, energy_score, beat_positions,
    duration, sample_rate, metadata.
    """
    return analyze_song(file_path)
