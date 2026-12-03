# import json
# from typing import List, Optional

# from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
# from fastapi.responses import FileResponse
# from sqlalchemy.orm import Session

# from app.database import get_db
# from app.models.song import Song, SongAnalysis
# from app.models.mix import Mix, MixTransition
# from app.schemas.mix import (
#     CompatibilityRequest,
#     CompatibilityResult,
#     MixCreate,
#     MixOut,
#     MixTransitionOut,
#     PairScore,
# )
# from app.services.mix_service import run_mix_generation
# from app.audio.compatibility import recommend_order, score_pair

# router = APIRouter(prefix="/mixes", tags=["mixes"])


# def _load_analysis(song: Song):
#     """Return a dict with analysis data from the ORM object."""
#     a = song.analysis
#     if not a:
#         return None
#     return {
#         "song_id": song.id,
#         "bpm": a.bpm or 120.0,
#         "estimated_key": a.estimated_key or "C major",
#         "energy_score": a.energy_score or 0.5,
#         "beat_positions": json.loads(a.beat_positions) if a.beat_positions else [],
#         "file_path": song.file_path,
#         "duration": song.duration or 180.0,
#     }


# @router.post("/compatibility", response_model=CompatibilityResult)
# def get_compatibility(
#     payload: CompatibilityRequest,
#     db: Session = Depends(get_db),
# ):
#     """Score permutations of 2–3 songs and return recommended order."""
#     if not (2 <= len(payload.song_ids) <= 3):
#         raise HTTPException(status_code=422, detail="2 or 3 song_ids required.")

#     songs = []
#     for sid in payload.song_ids:
#         song = db.query(Song).filter(Song.id == sid).first()
#         if not song:
#             raise HTTPException(status_code=404, detail=f"Song {sid} not found.")
#         if not song.analysis:
#             raise HTTPException(
#                 status_code=422,
#                 detail=f"Song {sid} has not been analyzed yet.",
#             )
#         songs.append(song)

#     analyses = [_load_analysis(s) for s in songs]

#     result = recommend_order(analyses)

#     # Build pair scores for all unique pairs
#     pair_scores = []
#     ids = payload.song_ids
#     for i in range(len(ids)):
#         for j in range(i + 1, len(ids)):
#             sc = score_pair(analyses[i], analyses[j])
#             pair_scores.append(
#                 PairScore(
#                     song_a_id=ids[i],
#                     song_b_id=ids[j],
#                     bpm_score=sc["bpm"],
#                     key_score=sc["key"],
#                     energy_score=sc["energy"],
#                     transition_score=sc["transition"],
#                     total_score=sc["total"],
#                 )
#             )

#     return CompatibilityResult(
#         recommended_order=result["order"],
#         overall_score=result["score"],
#         pair_scores=pair_scores,
#         all_permutations=result["all_permutations"],
#     )


# @router.post("/generate", response_model=MixOut)
# def generate_mix(
#     payload: MixCreate,
#     background_tasks: BackgroundTasks,
#     db: Session = Depends(get_db),
# ):
#     """Create a mix job and start background processing."""
#     if not (2 <= len(payload.song_order) <= 3):
#         raise HTTPException(status_code=422, detail="2 or 3 songs in song_order required.")

#     # Validate songs exist and have analysis
#     songs = []
#     for sid in payload.song_order:
#         song = db.query(Song).filter(Song.id == sid).first()
#         if not song:
#             raise HTTPException(status_code=404, detail=f"Song {sid} not found.")
#         if not song.analysis:
#             raise HTTPException(
#                 status_code=422,
#                 detail=f"Song {sid} must be analyzed before mixing.",
#             )
#         songs.append(song)

#     mix = Mix(
#         user_id=payload.user_id,
#         mix_name=payload.mix_name or f"NeuralMix-{payload.mixing_style.capitalize()}",
#         mixing_style=payload.mixing_style,
#         song_order=json.dumps(payload.song_order),
#         status="pending",
#         progress=0,
#     )
#     db.add(mix)
#     db.commit()
#     db.refresh(mix)

#     background_tasks.add_task(run_mix_generation, mix.id, payload.song_order, payload.mixing_style)

#     return _mix_to_out(mix)


# @router.get("/{mix_id}", response_model=MixOut)
# def get_mix_status(mix_id: int, db: Session = Depends(get_db)):
#     from sqlalchemy.orm import joinedload
#     try:
#         mix = (
#             db.query(Mix)
#             .options(joinedload(Mix.transitions))
#             .filter(Mix.id == mix_id)
#             .first()
#         )
#     except Exception as e:
#         # Handle transient SQLite lock errors gracefully
#         raise HTTPException(status_code=503, detail=f"Database temporarily unavailable: {e}")
#     if not mix:
#         raise HTTPException(status_code=404, detail="Mix not found.")
#     return _mix_to_out(mix)


# @router.get("/{mix_id}/download")
# def download_mix(mix_id: int, format: str = "mp3", db: Session = Depends(get_db)):
#     mix = db.query(Mix).filter(Mix.id == mix_id).first()
#     if not mix:
#         raise HTTPException(status_code=404, detail="Mix not found.")
#     if mix.status != "done" or not mix.output_path:
#         raise HTTPException(status_code=400, detail="Mix is not ready for download.")

#     import os
#     # Check if specific format file exists
#     base_path = mix.output_path.replace(".mp3", "").replace(".wav", "")
#     requested_path = f"{base_path}.{format}"
#     if not os.path.exists(requested_path):
#         # Fall back to whatever actually exists on disk
#         requested_path = mix.output_path
#     if not os.path.exists(requested_path):
#         raise HTTPException(status_code=404, detail="Mix file not found on disk.")

#     # Derive media type and filename from the ACTUAL file being served
#     actual_ext = os.path.splitext(requested_path)[1].lstrip(".").lower()
#     media_type = "audio/mpeg" if actual_ext == "mp3" else "audio/wav"
#     filename = f"{mix.mix_name or 'neuralmix'}.{actual_ext}"
#     return FileResponse(
#         path=requested_path,
#         media_type=media_type,
#         filename=filename,
#     )


# @router.get("", response_model=List[MixOut])
# def list_mixes(user_id: Optional[int] = None, db: Session = Depends(get_db)):
#     q = db.query(Mix)
#     if user_id:
#         q = q.filter(Mix.user_id == user_id)
#     mixes = q.order_by(Mix.created_at.desc()).limit(20).all()
#     return [_mix_to_out(m) for m in mixes]


# def _mix_to_out(mix: Mix) -> MixOut:
#     return MixOut(
#         id=mix.id,
#         mix_name=mix.mix_name,
#         mixing_style=mix.mixing_style,
#         song_order=json.loads(mix.song_order) if mix.song_order else None,
#         compatibility_score=mix.compatibility_score,
#         status=mix.status,
#         progress=mix.progress,
#         output_format=mix.output_format,
#         duration=mix.duration,
#         error_message=mix.error_message,
#         created_at=mix.created_at,
#         transitions=[
#             MixTransitionOut(
#                 id=t.id,
#                 mix_id=t.mix_id,
#                 source_song_id=t.source_song_id,
#                 target_song_id=t.target_song_id,
#                 transition_start=t.transition_start,
#                 transition_duration=t.transition_duration,
#                 tempo_adjustment=t.tempo_adjustment,
#                 transition_type=t.transition_type,
#             )
#             for t in (list(mix.transitions) if mix.transitions is not None else [])
#         ],
#     )

import os
import json
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models.song import Song
from app.models.mix import Mix
from app.schemas.mix import (
    CompatibilityRequest,
    CompatibilityResult,
    MixCreate,
    MixOut,
    MixTransitionOut,
    PairScore,
)
from app.services.mix_service import run_mix_generation
from app.audio.compatibility import recommend_order, score_pair

router = APIRouter(prefix="/mixes", tags=["mixes"])


def _load_analysis(song: Song):
    """Return a dict with analysis data from the ORM object."""
    a = song.analysis
    if not a:
        return None
    return {
        "song_id": song.id,
        "bpm": a.bpm or 120.0,
        "estimated_key": a.estimated_key or "C major",
        "energy_score": a.energy_score or 0.5,
        "beat_positions": json.loads(a.beat_positions) if a.beat_positions else [],
        "file_path": song.file_path,
        "duration": song.duration or 180.0,
    }


@router.post("/compatibility", response_model=CompatibilityResult)
def get_compatibility(
    payload: CompatibilityRequest,
    db: Session = Depends(get_db),
):
    """Score permutations of 2 or more songs and return recommended order."""
    if len(payload.song_ids) < 2:
        raise HTTPException(status_code=422, detail="At least 2 song_ids are required.")

    songs = []
    for sid in payload.song_ids:
        song = db.query(Song).filter(Song.id == sid).first()
        if not song:
            raise HTTPException(status_code=404, detail=f"Song {sid} not found.")
        if not song.analysis:
            raise HTTPException(
                status_code=422,
                detail=f"Song {sid} has not been analyzed yet.",
            )
        songs.append(song)

    analyses = [_load_analysis(s) for s in songs]
    result = recommend_order(analyses)

    # Build pair scores for all unique pairs
    pair_scores = []
    ids = payload.song_ids
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            sc = score_pair(analyses[i], analyses[j])
            pair_scores.append(
                PairScore(
                    song_a_id=ids[i],
                    song_b_id=ids[j],
                    bpm_score=sc["bpm"],
                    key_score=sc["key"],
                    energy_score=sc["energy"],
                    transition_score=sc["transition"],
                    total_score=sc["total"],
                )
            )

    return CompatibilityResult(
        recommended_order=result["order"],
        overall_score=result["score"],
        pair_scores=pair_scores,
        all_permutations=result["all_permutations"],
    )


@router.post("/generate", response_model=MixOut)
def generate_mix(
    payload: MixCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """Create a mix job for 2 or more songs and start background processing."""
    if len(payload.song_order) < 2:
        raise HTTPException(
            status_code=422, detail="At least 2 songs in song_order are required."
        )

    for sid in payload.song_order:
        song = db.query(Song).filter(Song.id == sid).first()
        if not song:
            raise HTTPException(status_code=404, detail=f"Song {sid} not found.")
        if not song.analysis:
            raise HTTPException(
                status_code=422,
                detail=f"Song {sid} must be analyzed before mixing.",
            )

    mix = Mix(
        user_id=payload.user_id,
        mix_name=payload.mix_name or f"NeuralMix-{payload.mixing_style.capitalize()}",
        mixing_style=payload.mixing_style,
        song_order=json.dumps(payload.song_order),
        status="pending",
        progress=0,
    )
    db.add(mix)
    db.commit()
    db.refresh(mix)

    background_tasks.add_task(
        run_mix_generation, mix.id, payload.song_order, payload.mixing_style
    )

    return _mix_to_out(mix)


@router.get("/{mix_id}", response_model=MixOut)
def get_mix_status(mix_id: int, db: Session = Depends(get_db)):
    try:
        mix = (
            db.query(Mix)
            .options(joinedload(Mix.transitions))
            .filter(Mix.id == mix_id)
            .first()
        )
    except Exception as e:
        raise HTTPException(
            status_code=503, detail=f"Database temporarily unavailable: {e}"
        )
    if not mix:
        raise HTTPException(status_code=404, detail="Mix not found.")
    return _mix_to_out(mix)


@router.get("/{mix_id}/download")
def download_mix(mix_id: int, format: str = "mp3", db: Session = Depends(get_db)):
    mix = db.query(Mix).filter(Mix.id == mix_id).first()
    if not mix:
        raise HTTPException(status_code=404, detail="Mix not found.")
    if mix.status != "done" or not mix.output_path:
        raise HTTPException(status_code=400, detail="Mix is not ready for download.")

    base_path = mix.output_path.replace(".mp3", "").replace(".wav", "")
    requested_path = f"{base_path}.{format}"
    if not os.path.exists(requested_path):
        requested_path = mix.output_path
    if not os.path.exists(requested_path):
        raise HTTPException(status_code=404, detail="Mix file not found on disk.")

    actual_ext = os.path.splitext(requested_path)[1].lstrip(".").lower()
    media_type = "audio/mpeg" if actual_ext == "mp3" else "audio/wav"
    filename = f"{mix.mix_name or 'neuralmix'}.{actual_ext}"
    return FileResponse(
        path=requested_path,
        media_type=media_type,
        filename=filename,
    )


@router.get("", response_model=List[MixOut])
def list_mixes(user_id: Optional[int] = None, db: Session = Depends(get_db)):
    q = db.query(Mix)
    if user_id:
        q = q.filter(Mix.user_id == user_id)
    mixes = q.order_by(Mix.created_at.desc()).limit(20).all()
    return [_mix_to_out(m) for m in mixes]


def _mix_to_out(mix: Mix) -> MixOut:
    return MixOut(
        id=mix.id,
        mix_name=mix.mix_name,
        mixing_style=mix.mixing_style,
        song_order=json.loads(mix.song_order) if mix.song_order else None,
        compatibility_score=mix.compatibility_score,
        status=mix.status,
        progress=mix.progress,
        output_format=mix.output_format,
        duration=mix.duration,
        error_message=mix.error_message,
        created_at=mix.created_at,
        transitions=[
            MixTransitionOut(
                id=t.id,
                mix_id=t.mix_id,
                source_song_id=t.source_song_id,
                target_song_id=t.target_song_id,
                transition_start=t.transition_start,
                transition_duration=t.transition_duration,
                tempo_adjustment=t.tempo_adjustment,
                transition_type=t.transition_type,
            )
            for t in (list(mix.transitions) if mix.transitions is not None else [])
        ],
    )
