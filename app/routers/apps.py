from sqlalchemy.orm import Session
from fastapi import APIRouter,Depends,HTTPException,status
from sqlalchemy import and_
from .. import models,oauth2,schemas
from ..database import get_db

router = APIRouter(prefix="/apps",tags=['Applications'])

@router.get("/me",response_model=list[schemas.ShowApplication])
def my_apps(db: Session = Depends(get_db),
            current_student=Depends(oauth2.get_current_student)):

    my_applications = db.query(models.Application).filter(
                            models.Application.student_id == current_student.id).all()

    return my_applications

@router.patch("/{id}",response_model=schemas.ShowApplicant)
def update_status(decision: schemas.PendingStatus,
                  id: int,
                  db: Session = Depends(get_db),
                  current_faculty=Depends(oauth2.get_current_faculty)):

    target_application = db.get(models.Application, id)

    if not target_application:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='Application not found')

    fac_verification = db.query(models.Project).join(models.Application).filter(and_(
        models.Application.project_id == target_application.project_id,
        models.Project.faculty_id == current_faculty.id)).first()

    if not fac_verification:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail='Ownership error')

    target_application.status = decision.status

    db.commit()
    db.refresh(target_application)
    return target_application