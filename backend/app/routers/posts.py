from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import select
from ..database import get_session
from ..models import ForumPost
from ..ai.analyzer import analyze_forum_post
import json

router = APIRouter()

@router.get("/", response_model=List[ForumPost])
def list_posts(session=Depends(get_session)):
    return session.exec(select(ForumPost).order_by(ForumPost.created_at.desc())).all()

@router.post("/", response_model=ForumPost)
def create_post(post: ForumPost, session=Depends(get_session)):
    session.add(post)
    session.commit()
    session.refresh(post)
    return post

@router.post("/{post_id}/analyze", response_model=ForumPost)
def ai_analyze_post(post_id: int, session=Depends(get_session)):
    post = session.get(ForumPost, post_id)
    if not post:
        raise HTTPException(404, "Post not found")
    result = analyze_forum_post(post.content)
    post.sentiment = result["sentiment"]
    post.quality_score = result["quality_score"]
    post.indicators = json.dumps(result["indicators"]) if result.get("indicators") else None
    post.needs_attention = bool(result.get("needs_attention"))
    session.add(post)
    session.commit()
    session.refresh(post)
    return post
