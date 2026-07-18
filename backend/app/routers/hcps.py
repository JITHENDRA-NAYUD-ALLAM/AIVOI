from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.crud import (
    create_hcp,
    delete_hcp,
    get_hcp,
    get_hcps,
    update_hcp,
)
from app.database import get_db
from app.schemas import HCPCreate, HCPResponse, HCPUpdate

router = APIRouter(prefix="/api/hcps", tags=["HCPs"])


@router.get("", response_model=list[HCPResponse])
def list_hcps(
    search: str | None = Query(None),
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
):
    return get_hcps(db, search=search, skip=skip, limit=limit)


@router.get("/{hcp_id}", response_model=HCPResponse)
def read_hcp(hcp_id: int, db: Session = Depends(get_db)):
    hcp = get_hcp(db, hcp_id)
    if not hcp:
        raise HTTPException(status_code=404, detail="HCP not found")
    return hcp


@router.post("", response_model=HCPResponse, status_code=201)
def create_hcp_endpoint(hcp: HCPCreate, db: Session = Depends(get_db)):
    return create_hcp(db, hcp)


@router.put("/{hcp_id}", response_model=HCPResponse)
def update_hcp_endpoint(hcp_id: int, hcp: HCPUpdate, db: Session = Depends(get_db)):
    updated = update_hcp(db, hcp_id, hcp)
    if not updated:
        raise HTTPException(status_code=404, detail="HCP not found")
    return updated


@router.delete("/{hcp_id}", status_code=204)
def delete_hcp_endpoint(hcp_id: int, db: Session = Depends(get_db)):
    if not delete_hcp(db, hcp_id):
        raise HTTPException(status_code=404, detail="HCP not found")
