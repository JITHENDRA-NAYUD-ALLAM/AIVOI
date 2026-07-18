from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class HCP(Base):
    __tablename__ = "hcps"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    specialty: Mapped[str | None] = mapped_column(String(255))
    institution: Mapped[str | None] = mapped_column(String(255))
    email: Mapped[str | None] = mapped_column(String(255))
    phone: Mapped[str | None] = mapped_column(String(50))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    interactions: Mapped[list["Interaction"]] = relationship(
        "Interaction", back_populates="hcp", cascade="all, delete-orphan"
    )


class Interaction(Base):
    __tablename__ = "interactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    hcp_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("hcps.id"), index=True)
    hcp_name: Mapped[str] = mapped_column(String(255), nullable=False)
    interaction_type: Mapped[str] = mapped_column(String(100), default="Meeting")
    interaction_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    attendees: Mapped[str | None] = mapped_column(Text)
    topics_discussed: Mapped[str | None] = mapped_column(Text)
    materials_shared: Mapped[str | None] = mapped_column(Text)
    samples_distributed: Mapped[str | None] = mapped_column(Text)
    sentiment: Mapped[str] = mapped_column(String(50), default="Neutral")
    outcomes: Mapped[str | None] = mapped_column(Text)
    follow_up_actions: Mapped[str | None] = mapped_column(Text)
    ai_suggested_followups: Mapped[str | None] = mapped_column(Text)
    voice_note_summary: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    hcp: Mapped["HCP | None"] = relationship("HCP", back_populates="interactions")
