from datetime import datetime
from typing import Optional
from sqlalchemy import Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Song(Base):
    __tablename__ = "songs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("users.id"), nullable=True)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    stored_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    duration: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    sample_rate: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    file_format: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    file_size: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    file_path: Mapped[str] = mapped_column(String(512), nullable=False)
    uploaded_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user: Mapped[Optional[object]] = relationship("User", back_populates="songs")
    analysis: Mapped[Optional["SongAnalysis"]] = relationship(
        "SongAnalysis", back_populates="song", uselist=False, cascade="all, delete-orphan"
    )


class SongAnalysis(Base):
    __tablename__ = "song_analysis"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    song_id: Mapped[int] = mapped_column(Integer, ForeignKey("songs.id"), unique=True, nullable=False)
    bpm: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    estimated_key: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    energy_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    # JSON stored as text in SQLite
    beat_positions: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    analysis_metadata: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    song: Mapped["Song"] = relationship("Song", back_populates="analysis")
