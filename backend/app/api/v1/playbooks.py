from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.provisioning import PlaybookCreate, PlaybookResponse
from app.models.provisioning import Playbook
from app.api.deps import get_current_user, require_roles
from app.models.auth import User

router = APIRouter()

@router.get("/", response_model=List[PlaybookResponse])
def list_playbooks(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return db.query(Playbook).all()

@router.post("/", response_model=PlaybookResponse)
def create_playbook(
    pb_in: PlaybookCreate,
    current_user: User = Depends(require_roles(["Superadministrador", "Administrador IAM"])),
    db: Session = Depends(get_db)
):
    existing = db.query(Playbook).filter((Playbook.code == pb_in.code) | (Playbook.name == pb_in.name)).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Playbook con este código o nombre ya existe")
    
    playbook = Playbook(**pb_in.model_dump())
    db.add(playbook)
    db.commit()
    db.refresh(playbook)
    return playbook

