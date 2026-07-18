from sqlalchemy.orm import Session

from app.models import HCP, Interaction
from app.schemas import HCPCreate, HCPUpdate, InteractionCreate, InteractionUpdate


def get_hcps(db: Session, search: str | None = None, skip: int = 0, limit: int = 50):
    query = db.query(HCP)
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            (HCP.name.ilike(pattern))
            | (HCP.specialty.ilike(pattern))
            | (HCP.institution.ilike(pattern))
        )
    return query.order_by(HCP.name).offset(skip).limit(limit).all()


def get_hcp(db: Session, hcp_id: int):
    return db.query(HCP).filter(HCP.id == hcp_id).first()


def create_hcp(db: Session, hcp: HCPCreate):
    db_hcp = HCP(**hcp.model_dump())
    db.add(db_hcp)
    db.commit()
    db.refresh(db_hcp)
    return db_hcp


def update_hcp(db: Session, hcp_id: int, hcp: HCPUpdate):
    db_hcp = get_hcp(db, hcp_id)
    if not db_hcp:
        return None
    for key, value in hcp.model_dump(exclude_unset=True).items():
        setattr(db_hcp, key, value)
    db.commit()
    db.refresh(db_hcp)
    return db_hcp


def delete_hcp(db: Session, hcp_id: int):
    db_hcp = get_hcp(db, hcp_id)
    if not db_hcp:
        return False
    db.delete(db_hcp)
    db.commit()
    return True


def get_interactions(
    db: Session,
    search: str | None = None,
    hcp_id: int | None = None,
    skip: int = 0,
    limit: int = 50,
):
    query = db.query(Interaction)
    if hcp_id:
        query = query.filter(Interaction.hcp_id == hcp_id)
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            (Interaction.hcp_name.ilike(pattern))
            | (Interaction.topics_discussed.ilike(pattern))
            | (Interaction.outcomes.ilike(pattern))
        )
    return query.order_by(Interaction.interaction_date.desc()).offset(skip).limit(limit).all()


def get_interaction(db: Session, interaction_id: int):
    return db.query(Interaction).filter(Interaction.id == interaction_id).first()


def create_interaction(db: Session, interaction: InteractionCreate):
    db_interaction = Interaction(**interaction.model_dump())
    db.add(db_interaction)
    db.commit()
    db.refresh(db_interaction)
    return db_interaction


def update_interaction(db: Session, interaction_id: int, interaction: InteractionUpdate):
    db_interaction = get_interaction(db, interaction_id)
    if not db_interaction:
        return None
    for key, value in interaction.model_dump(exclude_unset=True).items():
        setattr(db_interaction, key, value)
    db.commit()
    db.refresh(db_interaction)
    return db_interaction


def delete_interaction(db: Session, interaction_id: int):
    db_interaction = get_interaction(db, interaction_id)
    if not db_interaction:
        return False
    db.delete(db_interaction)
    db.commit()
    return True
