from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.agent.graph import run_agent
from app.database import get_db
from app.schemas import ChatRequest, ChatResponse, VoiceNoteRequest, VoiceNoteResponse

router = APIRouter(prefix="/api", tags=["AI Chat"])


@router.post("/chat", response_model=ChatResponse)
def chat_with_agent(request: ChatRequest, db: Session = Depends(get_db)):
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    history = [{"role": m.role, "content": m.content} for m in request.history]

    try:
        result = run_agent(
            db=db,
            message=request.message,
            history=history,
            interaction_id=request.interaction_id,
            current_form=request.current_form,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI agent error: {str(e)}")

    return ChatResponse(
        reply=result["reply"],
        tool_used=result.get("tool_used"),
        interaction=result.get("interaction"),
        form_updates=result.get("form_updates"),
        suggested_followups=result.get("suggested_followups"),
        hcps=result.get("hcps"),
    )


@router.post("/voice/summarize", response_model=VoiceNoteResponse)
def summarize_voice_note(request: VoiceNoteRequest, db: Session = Depends(get_db)):
    if not request.transcript.strip():
        raise HTTPException(status_code=400, detail="Transcript cannot be empty")

    try:
        result = run_agent(
            db=db,
            message=f"Summarize this voice note: {request.transcript}",
            interaction_id=request.interaction_id,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Voice summarization error: {str(e)}")

    form_updates = result.get("form_updates") or {}
    return VoiceNoteResponse(
        summary=form_updates.get("voice_note_summary", result["reply"]),
        extracted_fields=form_updates,
        sentiment=form_updates.get("sentiment", "Neutral"),
    )
