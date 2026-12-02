from datetime import datetime, timedelta, timezone
import jwt
from jwt.exceptions import InvalidTokenError
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from .models import Faculty,Student,Admin
from .database import get_db
from .config import settings

SECRET_KEY=settings.secret_key
ALGORITHM=settings.algorithm
ACCESS_TOKEN_EXPIRE_MINUTES=settings.access_token_expire_minutes

student_scheme = OAuth2PasswordBearer(tokenUrl="student/login",scheme_name="StudentAuth")
faculty_scheme = OAuth2PasswordBearer(tokenUrl="faculty/login",scheme_name="FacultyAuth")
admin_scheme = OAuth2PasswordBearer(tokenUrl="admin/login",scheme_name="AdminAuth")

def create_token(user_id: int,role: str) -> str:

    payload = {
        "sub": str(user_id),
        "role": role,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def token_reader(token: str,expected_role: str) -> int:

    try:
        payload = jwt.decode(token, SECRET_KEY,algorithms=[ALGORITHM])
    except InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail='invalid or expired token')
    
    if payload.get("role") != expected_role:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="wrong account type")
    return int(payload["sub"])

def get_current_student(token: str = Depends(student_scheme),
                        db: Session = Depends(get_db)):

    student = db.get(Student, token_reader(token, 'student'))

    if not student:
        raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail='Authorization failed'
        )

    return student

def get_current_faculty(token: str = Depends(faculty_scheme),
                        db: Session = Depends(get_db)):

    fac = db.get(Faculty, token_reader(token, 'faculty'))

    if not fac: 
            raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail='Authorization failed'
                    )

    if fac.status != "accepted":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Faculty account not approved")
    
    
    return fac

def get_current_admin(token: str = Depends(admin_scheme),
                      db: Session = Depends(get_db)):

    admin = db.get(Admin, token_reader(token, "admin"))

    if not admin:
        raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail='Authorization failed'
                        )    
    return admin