from app import models,passhash
from app.database import SessionLocal

def test_admin_login_wrong_pass_rejected(client):
    with SessionLocal() as db:
        db.add(models.Admin(name='me',email='bigguy',password=passhash.hasher('rightpass')))
        db.commit()

    r = client.post("admin/login",data={"username":"bigguy","password":"wrong"})
    assert r.status_code == 401

def test_admin_login_accepts_correct_pass(client):
    with SessionLocal() as db:
        db.add(models.Admin(name='me',email='bigguy',password=passhash.hasher('right')))
        db.commit()

    r = client.post('admin/login',data={"username": "bigguy", "password": "right"})
    assert r.status_code == 200
    assert 'access_token' in r.json()