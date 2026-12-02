from sqlalchemy.orm import Session
from fastapi import APIRouter,Depends,HTTPException,status
from sqlalchemy import and_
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

@router.post("/{id}/apply",status_code=status.HTTP_201_CREATED,response_model=schemas.ShowApplication)
def apply_for_project(
                      id: int,
                      db: Session=Depends(get_db),
                      current_student=Depends(oauth2.get_current_student)
                      ):

    get_project = db.get(models.Project, id)

    if not get_project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail='Project does not exist')

    already_applied = db.query(models.Application).filter(
        and_(models.Application.student_id == current_student.id,
             models.Application.project_id == id)).first()

    if already_applied:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,detail='Already Applied')

    new_application = models.Application(
                                         student_id=current_student.id,
                                         project_id=get_project.id
                                         )

    db.add(new_application)
    db.commit()
    db.refresh(new_application)
    return new_application

@router.get("/{id}/apps",response_model=list[schemas.ShowApplicant])
def get_project_apps(id: int,
                     db: Session = Depends(get_db),
                     current_faculty=Depends(oauth2.get_current_faculty)):

    project_exists = db.get(models.Project, id)

    if not project_exists:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='no project found')

    if project_exists.faculty_id != current_faculty.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail='Not your project')


    project_apps = db.query(models.Application).join(models.Project).filter(
        models.Project.id == id).all()

    return project_apps

