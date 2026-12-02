from fastapi import FastAPI
from sqlalchemy import text
from .routers import students,faculty,projects,pages,apps,admin


app = FastAPI(title="CampusVault",version="0.1.0")

app.include_router(students.router)
app.include_router(faculty.router)
app.include_router(projects.router)
app.include_router(pages.router)
app.include_router(apps.router)
app.include_router(admin.router)