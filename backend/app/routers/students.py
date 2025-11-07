from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import select
from ..database import get_session
from ..models import Student, ForumPost, Intervention
from ..ai.analyzer import generate_personalized_interventions

router = APIRouter()

@router.get("/", response_model=List[Student])
def list_students(session=Depends(get_session)):
    return session.exec(select(Student).order_by(Student.full_name)).all()

@router.post("/", response_model=Student)
def create_student(student: Student, session=Depends(get_session)):
    existing = session.exec(select(Student).where(Student.email == student.email)).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already exists")
    session.add(student)
    session.commit()
    session.refresh(student)
    return student

@router.get("/{student_id}", response_model=Student)
def get_student(student_id: int, session=Depends(get_session)):
    student = session.get(Student, student_id)
    if not student:
        raise HTTPException(404, "Student not found")
    return student

@router.patch("/{student_id}", response_model=Student)
def update_student(student_id: int, patch: Student, session=Depends(get_session)):
    student = session.get(Student, student_id)
    if not student:
        raise HTTPException(404, "Student not found")
    for field, value in patch.dict(exclude_unset=True).items():
        setattr(student, field, value)
    session.add(student)
    session.commit()
    session.refresh(student)
    return student

@router.delete("/{student_id}")
def delete_student(student_id: int, session=Depends(get_session)):
    student = session.get(Student, student_id)
    if not student:
        raise HTTPException(404, "Student not found")
    session.delete(student)
    session.commit()
    return {"ok": True}

@router.post("/{student_id}/generate_interventions", response_model=List[Intervention])
def generate_interventions(student_id: int, session=Depends(get_session)):
    student = session.get(Student, student_id)
    if not student:
        raise HTTPException(404, "Student not found")

    posts = session.exec(select(ForumPost).where(ForumPost.student_id == student_id).order_by(ForumPost.created_at.desc()).limit(5)).all()
    indicators = []
    for p in posts:
        if p.indicators:
            try:
                import json
                indicators.extend(json.loads(p.indicators))
            except Exception:
                pass
    suggestions = generate_personalized_interventions(student.engagement_score, student.learning_style, indicators)

    created: List[Intervention] = []
    for s in suggestions:
        inter = Intervention(student_id=student_id, ai_generated=True, status="pending", **s)
        session.add(inter)
        session.commit()
        session.refresh(inter)
        created.append(inter)
    return created
