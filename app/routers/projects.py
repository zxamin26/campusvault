from sqlalchemy.orm import Session
from fastapi import APIRouter,Depends,HTTPException,status
from .. import models,schemas,oauth2
from ..database import get_db

router = APIRouter(prefix="/projects",tags=['Projects'])

@router.post("/",response_model=schemas.CreateProject)
def create_project(project: schemas.CreateProject,
                   current_faculty = Depends(oauth2.get_current_faculty),
                   db: Session = Depends(get_db)
                   ):
    
    new_project = models.Project(
        faculty_id=current_faculty.id,
        **project.model_dump()
                                 )
    db.add(new_project)
    db.commit()
    db.refresh(new_project)
    return new_project

@router.get("/listprojects")
def list_projects(db: Session = Depends(get_db)):

    results = db.query(models.Project).group_by(models.Project.id).all()

    return results