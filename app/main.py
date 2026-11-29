from fastapi import FastAPI
from sqlalchemy import text
from .database import engine
from .routers import students,faculty,projects
from . import models

app = FastAPI(title="CampusVault",version="0.1.0")

app.include_router(students.router)
app.include_router(faculty.router)
app.include_router(projects.router)

@app.get("/health")
def greet():
    return {'status': 'healthy'}

with engine.connect() as conn:
    result = conn.execute(text("SELECT 1"))
    print(result.fetchone())