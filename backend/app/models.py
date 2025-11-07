from typing import Optional
from datetime import datetime
from sqlmodel import SQLModel, Field, Relationship

class Student(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    full_name: str
    email: str
    learning_style: Optional[str] = Field(default=None, description="Visual/Auditory/Kinesthetic/Reading-Writing")
    engagement_score: float = 0.0
    risk_level: Optional[str] = Field(default="low")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    posts: list["ForumPost"] = Relationship(back_populates="student")
    interventions: list["Intervention"] = Relationship(back_populates="student")

class ForumPost(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    student_id: int = Field(foreign_key="student.id")
    title: str
    content: str
    sentiment: Optional[str] = None
    quality_score: Optional[float] = None
    indicators: Optional[str] = Field(default=None, description="JSON-encoded list of indicators")
    needs_attention: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)

    student: Optional["Student"] = Relationship(back_populates="posts")

class LearningModule(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    description: str
    module_type: str
    learning_style: Optional[str] = None
    difficulty: Optional[str] = None
    duration_minutes: Optional[int] = 0
    content: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Intervention(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    student_id: int = Field(foreign_key="student.id")
    type: str
    description: str
    reason: Optional[str] = None
    priority: Optional[str] = Field(default="medium")
    ai_generated: bool = False
    status: Optional[str] = Field(default="pending")
    created_at: datetime = Field(default_factory=datetime.utcnow)

    student: Optional["Student"] = Relationship(back_populates="interventions")

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    full_name: str
    email: str
    role: str = Field(default="admin")
    active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
