from sqlalchemy.orm import Session
from fastapi import APIRouter,Depends,HTTPException,status
from .. import models,passhash,oauth2
from ..database import get_db
from fastapi.security import OAuth2PasswordRequestForm

router = APIRouter(prefix='/faculty',tags=['Faculty'])

@router.post("/login")
def facuty_login(user_creds: OAuth2PasswordRequestForm = Depends(),
                 db: Session = Depends(get_db)):
    
    fac = db.query(models.Faculty).filter(models.Faculty.email == user_creds.username).first()
    if not fac or not passhash.verify_pass(user_creds.password,fac.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='invalid credentials'
        )

    return {"access_token": oauth2.create_token(fac.id, 'faculty'),
            "token_type":"bearer"}



    
