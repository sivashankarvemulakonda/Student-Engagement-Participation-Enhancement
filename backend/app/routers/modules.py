from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import select
from ..database import get_session
from ..models import LearningModule

router = APIRouter()

@router.get("/", response_model=List[LearningModule])
def list_modules(session=Depends(get_session)):
    return session.exec(select(LearningModule).order_by(LearningModule.created_at.desc())).all()

@router.post("/", response_model=LearningModule)
def create_module(module: LearningModule, session=Depends(get_session)):
    session.add(module)
    session.commit()
    session.refresh(module)
    return module

@router.get("/{module_id}", response_model=LearningModule)
def get_module(module_id: int, session=Depends(get_session)):
    module = session.get(LearningModule, module_id)
    if not module:
        raise HTTPException(404, "Module not found")
    return module
