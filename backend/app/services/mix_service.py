"""
Mix service — runs in a BackgroundTask.
Loads analyses from DB, runs the mixing engine, persists results.
"""
import asyncio
import json
import os
import traceback
from typing import List

from app.database import SessionLocal
from app.models.mix import Mix, MixTransition
from app.models.song import Song
from app.audio.mixer import generate_mix


def _get_analysis_dict(song: Song) -> dict:
    a = song.analysis
    return {
        "song_id": song.id,
        "bpm": a.bpm or 120.0,
        "estimated_key": a.estimated_key or "C major",
        "energy_score": a.energy_score or 0.5,
        "beat_positions": json.loads(a.beat_positions) if a.beat_positions else [],
        "file_path": song.file_path,
        "duration": song.duration or 180.0,
    }


def run_mix_generation(mix_id: int, song_order: List[int], mixing_style: str):
    """
    Background task — runs synchronously in a thread pool.
    Uses a fresh DB session (not the request session).
    """
    db = SessionLocal()
    try:
        mix = db.query(Mix).filter(Mix.id == mix_id).first()
        if not mix:
            return

        mix.status = "processing"
        mix.progress = 5
        db.commit()
        _broadcast_sync(mix_id, 5, "Loading audio files")

        # Load analysis for each song in order
        analyses = []
        for sid in song_order:
            song = db.query(Song).filter(Song.id == sid).first()
            if not song or not song.analysis:
                raise ValueError(f"Song {sid} has no analysis.")
            analyses.append(_get_analysis_dict(song))

        def progress_cb(pct: int, stage: str):
            mix.progress = pct
            db.commit()
            _broadcast_sync(mix_id, pct, stage)

        # Run the actual mixing engine
        result = generate_mix(analyses, mixing_style, progress_callback=progress_cb)

        # Persist transitions
        for t in result["transitions"]:
            transition = MixTransition(
                mix_id=mix_id,
                source_song_id=t["source_song_id"],
                target_song_id=t["target_song_id"],
                transition_start=t["transition_start"],
                transition_duration=t["transition_duration"],
                tempo_adjustment=t["tempo_adjustment"],
                transition_type=t["transition_type"],
            )
            db.add(transition)

        mix.status = "done"
        mix.progress = 100
        mix.output_path = result["output_path"]
        # Determine actual format from output path
        mix.output_format = "mp3" if result["output_path"].endswith(".mp3") else "wav"
        mix.duration = result["duration"]
        db.commit()
        _broadcast_sync(mix_id, 100, "Done!")

    except Exception as e:
        traceback.print_exc()
        db = SessionLocal()
        mix = db.query(Mix).filter(Mix.id == mix_id).first()
        if mix:
            mix.status = "failed"
            mix.error_message = str(e)
            db.commit()
        _broadcast_sync(mix_id, 0, f"Error: {e}")
    finally:
        db.close()


def _broadcast_sync(mix_id: int, progress: int, stage: str):
    """
    Fire-and-forget broadcast from a sync context.
    Uses a new event loop per call if none is running.
    """
    try:
        from app.routers.ws import broadcast_progress
        loop = asyncio.new_event_loop()
        loop.run_until_complete(broadcast_progress(mix_id, progress, stage))
        loop.close()
    except Exception:
        pass  # WebSocket broadcast is best-effort
