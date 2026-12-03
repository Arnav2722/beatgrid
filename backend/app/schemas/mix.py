# from datetime import datetime
# from typing import Optional, List, Dict, Any
# from pydantic import BaseModel


# class PairScore(BaseModel):
#     song_a_id: int
#     song_b_id: int
#     bpm_score: float
#     key_score: float
#     energy_score: float
#     transition_score: float
#     total_score: float


# class CompatibilityResult(BaseModel):
#     recommended_order: List[int]  # song ids in best order
#     overall_score: float
#     pair_scores: List[PairScore]
#     all_permutations: List[Dict[str, Any]]  # each permutation with its score


# class MixTransitionOut(BaseModel):
#     id: int
#     mix_id: int
#     source_song_id: int
#     target_song_id: int
#     transition_start: Optional[float]
#     transition_duration: Optional[float]
#     tempo_adjustment: Optional[float]
#     transition_type: Optional[str]

#     model_config = {"from_attributes": True}


# class MixCreate(BaseModel):
#     song_ids: List[int]  # 2 or 3 songs
#     song_order: List[int]  # ordered song ids
#     mixing_style: str = "smooth"  # party | smooth | club
#     mix_name: Optional[str] = None
#     user_id: Optional[int] = None


# class MixOut(BaseModel):
#     id: int
#     mix_name: Optional[str]
#     mixing_style: str
#     song_order: Optional[List[int]]
#     compatibility_score: Optional[float]
#     status: str
#     progress: int
#     output_format: Optional[str]
#     duration: Optional[float]
#     error_message: Optional[str]
#     created_at: datetime
#     transitions: List[MixTransitionOut] = []

#     model_config = {"from_attributes": True}


# class CompatibilityRequest(BaseModel):
#     song_ids: List[int]  # 2 or 3 songs

from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class PairScore(BaseModel):
    song_a_id: int
    song_b_id: int
    bpm_score: float
    key_score: float
    energy_score: float
    transition_score: float
    total_score: float


class CompatibilityResult(BaseModel):
    recommended_order: List[int]  # song ids in best order
    overall_score: float
    pair_scores: List[PairScore]
    all_permutations: List[Dict[str, Any]]  # top permutations with scores


class MixTransitionOut(BaseModel):
    id: int
    mix_id: int
    source_song_id: int
    target_song_id: int
    transition_start: Optional[float]
    transition_duration: Optional[float]
    tempo_adjustment: Optional[float]
    transition_type: Optional[str]

    model_config = {"from_attributes": True}


class MixCreate(BaseModel):
    song_ids: Optional[List[int]] = Field(default=None, min_length=2)
    song_order: List[int] = Field(..., min_length=2)  # 2 or more ordered song ids
    mixing_style: str = "smooth"  # party | smooth | club
    mix_name: Optional[str] = None
    user_id: Optional[int] = None


class MixOut(BaseModel):
    id: int
    mix_name: Optional[str]
    mixing_style: str
    song_order: Optional[List[int]]
    compatibility_score: Optional[float]
    status: str
    progress: int
    output_format: Optional[str]
    duration: Optional[float]
    error_message: Optional[str]
    created_at: datetime
    transitions: List[MixTransitionOut] = []

    model_config = {"from_attributes": True}


class CompatibilityRequest(BaseModel):
    song_ids: List[int] = Field(..., min_length=2)  # 2 or more songs
