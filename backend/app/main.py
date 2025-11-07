from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import create_db_and_tables
from .routers import students, posts, modules, interventions, analytics, users

app = FastAPI(title="AI Engagement Facilitator", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

app.include_router(students.router, prefix="/api/students", tags=["students"])
app.include_router(posts.router, prefix="/api/posts", tags=["posts"])
app.include_router(modules.router, prefix="/api/modules", tags=["modules"])
app.include_router(interventions.router, prefix="/api/interventions", tags=["interventions"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["analytics"]) 
app.include_router(users.router, prefix="/api/users", tags=["users"]) 
