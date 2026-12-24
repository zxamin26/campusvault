from sqlalchemy.orm import Session
from fastapi import APIRouter,Depends,HTTPException,status
from .. import models,passhash,schemas,oauth2
from ..database import get_db
from pydantic import EmailStr
from fastapi.security import OAuth2PasswordRequestForm
from datetime import datetime,timezone

router = APIRouter(prefix='/admin',tags=['Admin Panel'])

@router.post("/login")
def admin_login(user_creds: OAuth2PasswordRequestForm = Depends(),
                db: Session = Depends(get_db)):

    admin = db.query(models.Admin).filter(
        models.Admin.email == user_creds.username).first()

    if not admin or not passhash.verify_pass(user_creds.password,admin.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail='Verification Failed')

    return {"access_token": oauth2.create_token(admin.id, "admin"),
            "token_type": "bearer"}

@router.patch("/{id}",response_model=schemas.ShowFaculty)
def faculty_request_update(id: int,
                           decision: schemas.PendingStatus,
                           db: Session = Depends(get_db),
                           current_admin=Depends(oauth2.get_current_admin)):

    target_fac = db.get(models.Faculty, id)

    if not target_fac:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Request not found")

    admin_verif = db.query(models.Admin).filter(
        models.Admin.password == current_admin.password).first()

    if not admin_verif:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Unauthorized")

    target_fac.status = decision.status
    target_fac.reviewed_by = current_admin.id
    target_fac.reviewed_at = datetime.now(timezone.utc)

    db.add(target_fac)
    db.commit()
    return target_fac

@router.get("/faculty",response_model=list[schemas.ShowFaculty])
def show_faculty(db: Session = Depends(get_db),
                 current_admin=Depends(oauth2.get_current_admin)):

    facs = db.query(models.Faculty).all()

    return facs