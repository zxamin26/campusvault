from sqlalchemy.orm import Session
from fastapi import APIRouter,Depends,HTTPException,status
from .. import models,schemas,passhash
from ..database import get_db

router = APIRouter(prefix='/student',tags=['Students'])

@router.post("/signup",response_model=schemas.ShowStudent,status_code=status.HTTP_201_CREATED)
def create_student(student: schemas.StudentSignup,db: Session = Depends(get_db)):
    hashed_pass = passhash.hasher(student.password)
    student.password = hashed_pass
    new_student = models.Student(**student.model_dump())
    db.add(new_student)
    db.commit()
    db.refresh(new_student)
    return new_student