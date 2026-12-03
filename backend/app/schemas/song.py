from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel


class SongOut(BaseModel):
    id: int
    original_filename: str
    stored_filename: str
    duration: Optional[float]
    sample_rate: Optional[int]
    file_format: Optional[str]
    file_size: Optional[int]
    uploaded_at: datetime

    model_config = {"from_attributes": True}


class SongAnalysisOut(BaseModel):
    id: int
    song_id: int
    bpm: Optional[float]
    estimated_key: Optional[str]
    energy_score: Optional[float]
    beat_positions: Optional[List[float]]
    analysis_metadata: Optional[dict]
    created_at: datetime

    model_config = {"from_attributes": True}


class SongWithAnalysis(SongOut):
    analysis: Optional[SongAnalysisOut] = None
