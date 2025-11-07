from typing import Dict
from fastapi import APIRouter, Depends
from sqlmodel import select
from ..database import get_session
from ..models import Student, ForumPost, Intervention

router = APIRouter()

@router.get("/metrics", response_model=dict[str, int])
def get_metrics(session=Depends(get_session)):
    total_students = len(session.exec(select(Student.id)).all())
    total_posts = len(session.exec(select(ForumPost.id)).all())
    needs_attention = len(session.exec(select(ForumPost.id).where(ForumPost.needs_attention == True)).all())  # noqa: E712

    recent_interventions = len(session.exec(select(Intervention.id)).all())

    at_risk = len(session.exec(select(Student.id).where(Student.risk_level == "high")).all())

    return {
        "total_students": total_students,
        "total_posts": total_posts,
        "posts_needing_attention": needs_attention,
        "interventions": recent_interventions,
        "students_at_risk": at_risk,
    }
