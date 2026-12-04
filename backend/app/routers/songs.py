import os
import uuid
import json
from typing import List, Optional

from fastapi import APIRouter, Depends, File, UploadFile, HTTPException, Form, BackgroundTasks
from sqlalchemy.orm import Session

from app.database import get_db
from app.config import settings
from app.models.song import Song, SongAnalysis
from app.schemas.song import SongOut, SongAnalysisOut, SongWithAnalysis
from app.services.storage_service import save_upload
from app.services.audio_service import analyze_song_file

router = APIRouter(prefix="/songs", tags=["songs"])

ALLOWED_TYPES = {
    "audio/mpeg", "audio/mp3", "audio/wav", "audio/x-wav",
    "audio/wave", "audio/vnd.wave",
}
ALLOWED_EXTENSIONS = {".mp3", ".wav", ".wave"}


def _validate_audio_file(file: UploadFile):
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=422,
            detail=f"Unsupported file extension '{ext}'. Allowed: mp3, wav",
        )
    # Content-type check (browsers may send various types)
    ct = (file.content_type or "").lower()
    if ct and ct not in ALLOWED_TYPES and not ct.startswith("audio/"):
        raise HTTPException(
            status_code=422,
            detail=f"Unsupported content type '{ct}'.",
        )


@router.post("/upload", response_model=List[SongOut])
async def upload_songs(
    files: List[UploadFile] = File(...),
    user_id: Optional[int] = Form(None),
    db: Session = Depends(get_db),
):
    """Upload 1–3 audio files. Returns list of Song records."""
    if not files:
        raise HTTPException(status_code=422, detail="No files provided.")
    if len(files) > 10:
        raise HTTPException(status_code=422, detail="Maximum 10 files allowed.")

    results = []
    for file in files:
        _validate_audio_file(file)

        # Read content to check size
        content = await file.read()
        if len(content) > settings.max_upload_bytes:
            raise HTTPException(
                status_code=413,
                detail=f"File '{file.filename}' exceeds {settings.max_upload_mb} MB limit.",
            )

        # Save to disk
        ext = os.path.splitext(file.filename or "file.mp3")[1].lower()
        stored_name, file_path = save_upload(content, ext)

        # Persist Song row
        song = Song(
            user_id=user_id,
            original_filename=file.filename or stored_name,
            stored_filename=stored_name,
            file_path=file_path,
            file_size=len(content),
            file_format=ext.lstrip("."),
        )
        db.add(song)
        db.commit()
        db.refresh(song)
        results.append(song)

    return results


@router.post("/analyze", response_model=SongAnalysisOut)
def analyze_song(
    song_id: int,
    db: Session = Depends(get_db),
):
    """Trigger audio analysis for a song. Returns analysis results."""
    song = db.query(Song).filter(Song.id == song_id).first()
    if not song:
        raise HTTPException(status_code=404, detail="Song not found.")

    # Return cached analysis if already done
    if song.analysis:
        analysis = song.analysis
        return _build_analysis_out(analysis)

    # Run analysis
    result = analyze_song_file(song.file_path)

    # Persist
    analysis = SongAnalysis(
        song_id=song.id,
        bpm=result["bpm"],
        estimated_key=result["estimated_key"],
        energy_score=result["energy_score"],
        beat_positions=json.dumps(result["beat_positions"]),
        analysis_metadata=json.dumps(result["metadata"]),
    )

    # Also update song duration/sample_rate from analysis
    song.duration = result["duration"]
    song.sample_rate = result["sample_rate"]

    db.add(analysis)
    db.commit()
    db.refresh(analysis)

    return _build_analysis_out(analysis)


@router.get("/{song_id}/analysis", response_model=SongAnalysisOut)
def get_analysis(song_id: int, db: Session = Depends(get_db)):
    """Retrieve existing analysis for a song."""
    song = db.query(Song).filter(Song.id == song_id).first()
    if not song:
        raise HTTPException(status_code=404, detail="Song not found.")
    if not song.analysis:
        raise HTTPException(status_code=404, detail="Analysis not yet performed.")
    return _build_analysis_out(song.analysis)


@router.get("/{song_id}", response_model=SongWithAnalysis)
def get_song(song_id: int, db: Session = Depends(get_db)):
    song = db.query(Song).filter(Song.id == song_id).first()
    if not song:
        raise HTTPException(status_code=404, detail="Song not found.")
    out = SongWithAnalysis.model_validate(song)
    if song.analysis:
        out.analysis = _build_analysis_out(song.analysis)
    return out


def _build_analysis_out(analysis: SongAnalysis) -> SongAnalysisOut:
    return SongAnalysisOut(
        id=analysis.id,
        song_id=analysis.song_id,
        bpm=analysis.bpm,
        estimated_key=analysis.estimated_key,
        energy_score=analysis.energy_score,
        beat_positions=json.loads(analysis.beat_positions) if analysis.beat_positions else [],
        analysis_metadata=json.loads(analysis.analysis_metadata) if analysis.analysis_metadata else {},
        created_at=analysis.created_at,
    )
