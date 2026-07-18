from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.crud import (
    create_interaction,
    delete_interaction,
    get_interaction,
    get_interactions,
    update_interaction,
)
from app.database import get_db
from app.schemas import InteractionCreate, InteractionResponse, InteractionUpdate

router = APIRouter(prefix="/api/interactions", tags=["Interactions"])


@router.get("", response_model=list[InteractionResponse])
def list_interactions(
    search: str | None = Query(None),
    hcp_id: int | None = Query(None),
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
):
    return get_interactions(db, search=search, hcp_id=hcp_id, skip=skip, limit=limit)


@router.get("/{interaction_id}", response_model=InteractionResponse)
def read_interaction(interaction_id: int, db: Session = Depends(get_db)):
    interaction = get_interaction(db, interaction_id)
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return interaction


@router.post("", response_model=InteractionResponse, status_code=201)
def create_interaction_endpoint(
    interaction: InteractionCreate, db: Session = Depends(get_db)
):
    return create_interaction(db, interaction)


@router.put("/{interaction_id}", response_model=InteractionResponse)
def update_interaction_endpoint(
    interaction_id: int,
    interaction: InteractionUpdate,
    db: Session = Depends(get_db),
):
    updated = update_interaction(db, interaction_id, interaction)
    if not updated:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return updated


@router.delete("/{interaction_id}", status_code=204)
def delete_interaction_endpoint(interaction_id: int, db: Session = Depends(get_db)):
    if not delete_interaction(db, interaction_id):
        raise HTTPException(status_code=404, detail="Interaction not found")
