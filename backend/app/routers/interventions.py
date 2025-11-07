from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import select
from ..database import get_session
from ..models import Intervention

router = APIRouter()

@router.get("/", response_model=List[Intervention])
def list_interventions(session=Depends(get_session)):
    return session.exec(select(Intervention).order_by(Intervention.created_at.desc())).all()

@router.post("/", response_model=Intervention)
def create_intervention(inter: Intervention, session=Depends(get_session)):
    session.add(inter)
    session.commit()
    session.refresh(inter)
    return inter
