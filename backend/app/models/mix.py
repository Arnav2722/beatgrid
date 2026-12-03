from datetime import datetime
from typing import Optional
from sqlalchemy import Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Mix(Base):
    __tablename__ = "mixes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("users.id"), nullable=True)
    mix_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    mixing_style: Mapped[str] = mapped_column(String(20), nullable=False, default="smooth")
    # JSON list of song ids in order
    song_order: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    compatibility_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    # pending | processing | done | failed
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="pending")
    progress: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    output_path: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    output_format: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    duration: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user: Mapped[Optional[object]] = relationship("User", back_populates="mixes")
    transitions: Mapped[list["MixTransition"]] = relationship(
        "MixTransition", back_populates="mix", cascade="all, delete-orphan",
        lazy="select",
    )


class MixTransition(Base):
    __tablename__ = "mix_transitions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    mix_id: Mapped[int] = mapped_column(Integer, ForeignKey("mixes.id"), nullable=False)
    source_song_id: Mapped[int] = mapped_column(Integer, ForeignKey("songs.id"), nullable=False)
    target_song_id: Mapped[int] = mapped_column(Integer, ForeignKey("songs.id"), nullable=False)
    transition_start: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    transition_duration: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    tempo_adjustment: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    transition_type: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)

    mix: Mapped["Mix"] = relationship("Mix", back_populates="transitions")
