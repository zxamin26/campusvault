from sqlalchemy.orm import Session
from fastapi import APIRouter,Depends,HTTPException,status
from .. import models,schemas,passhash,oauth2
from ..database import get_db
from fastapi.security import OAuth2PasswordRequestForm

router = APIRouter(prefix='/student',tags=['Students'])

@router.post("/signup",response_model=schemas.ShowStudent,status_code=status.HTTP_201_CREATED)
def create_student(student: schemas.StudentSignup,db: Session = Depends(get_db)):
    existing = db.query(models.Student).filter(models.Student.rollno == student.rollno).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,
            detail='Student with that rollno already exists')

    hashed_pass = passhash.hasher(student.password)
    student.password = hashed_pass
    new_student = models.Student(**student.model_dump())
    db.add(new_student)
    db.commit()
    db.refresh(new_student)
    return new_student

@router.post("/login")
def student_login(user_creds: OAuth2PasswordRequestForm = Depends(),db: Session = Depends(get_db)):

    student = db.query(models.Student).filter(models.Student.rollno == user_creds.username).first()

    if not student or not passhash.verify_pass(user_creds.password,student.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail='invalid credentials')
    return {"access_token": oauth2.create_token(student.id,'student'),
            "token_type":"bearer"}

