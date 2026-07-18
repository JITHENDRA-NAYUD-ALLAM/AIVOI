from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class HCPBase(BaseModel):
    name: str
    specialty: Optional[str] = None
    institution: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None


class HCPCreate(HCPBase):
    pass


class HCPUpdate(BaseModel):
    name: Optional[str] = None
    specialty: Optional[str] = None
    institution: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None


class HCPResponse(HCPBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


class InteractionBase(BaseModel):
    hcp_id: Optional[int] = None
    hcp_name: str
    interaction_type: str = "Meeting"
    interaction_date: datetime
    attendees: Optional[str] = None
    topics_discussed: Optional[str] = None
    materials_shared: Optional[str] = None
    samples_distributed: Optional[str] = None
    sentiment: str = "Neutral"
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None
    ai_suggested_followups: Optional[str] = None
    voice_note_summary: Optional[str] = None


class InteractionCreate(InteractionBase):
    pass


class InteractionUpdate(BaseModel):
    hcp_id: Optional[int] = None
    hcp_name: Optional[str] = None
    interaction_type: Optional[str] = None
    interaction_date: Optional[datetime] = None
    attendees: Optional[str] = None
    topics_discussed: Optional[str] = None
    materials_shared: Optional[str] = None
    samples_distributed: Optional[str] = None
    sentiment: Optional[str] = None
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None
    ai_suggested_followups: Optional[str] = None
    voice_note_summary: Optional[str] = None


class InteractionResponse(InteractionBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str
    interaction_id: Optional[int] = None
    current_form: Optional[dict] = None
    history: list[ChatMessage] = Field(default_factory=list)


class ChatResponse(BaseModel):
    reply: str
    tool_used: Optional[str] = None
    interaction: Optional[dict] = None
    form_updates: Optional[dict] = None
    suggested_followups: Optional[list[str]] = None
    hcps: Optional[list[dict]] = None


class VoiceNoteRequest(BaseModel):
    transcript: str
    interaction_id: Optional[int] = None


class VoiceNoteResponse(BaseModel):
    summary: str
    extracted_fields: dict
    sentiment: str
