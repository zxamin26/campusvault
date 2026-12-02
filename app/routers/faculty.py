from sqlalchemy.orm import Session
from fastapi import APIRouter,Depends,HTTPException,status
from .. import models,passhash,oauth2,schemas
from ..database import get_db
from fastapi.security import OAuth2PasswordRequestForm

router = APIRouter(prefix='/faculty',tags=['Faculty'])

@router.post("/signup",status_code=status.HTTP_201_CREATED,response_model=schemas.ShowFaculty)
def faculty_signup(user_creds: schemas.FacultySignup,
                   db: Session = Depends(get_db)):

    fac = db.query(models.Faculty).filter(models.Faculty.email == user_creds.email).first()

    if fac:
        raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail='Faculty already signed up'
                )

    hashed_pass = passhash.hasher(user_creds.password)
    user_creds.password = hashed_pass
    
    new_fac = models.Faculty(**user_creds.model_dump())

    db.add(new_fac)
    db.commit()
    db.refresh(new_fac)
    return new_fac

@router.post("/login")
def facuty_login(user_creds: OAuth2PasswordRequestForm = Depends(),
                 db: Session = Depends(get_db)):
    
    fac = db.query(models.Faculty).filter(models.Faculty.email == user_creds.username).first()

    if not fac or not passhash.verify_pass(user_creds.password,fac.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='invalid credentials'
        )

    if fac.status == "pending":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your registration is pending admin review.",
        )

    if fac.status == "rejected":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your registration was rejected. Contact the department admin.",
        )

    if fac.status != "accepted":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your account is not approved for access.",
        )

    return {"access_token": oauth2.create_token(fac.id, 'faculty'),
            "token_type":"bearer"}



    
