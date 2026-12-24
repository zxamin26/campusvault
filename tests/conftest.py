from dotenv import dotenv_values
import os
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import engine
from app.models import Base
from app.database import SessionLocal
from app.models import Admin
from app.passhash import hasher

os.environ.update(dotenv_values('.env.test'))
assert os.environ["SQLALCHEMY_DATABASE_URL"].endswith('_test'), 'not a test DB, refusing'

@pytest.fixture(autouse=True)
def clean_db():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield

@pytest.fixture
def client():
    return TestClient(app)

@pytest.fixture
def student_headers(client):
    client.post('/student/signup',json={'rollno': 'R1', 'password': 'pass1', 'semester': 1})

    login = client.post('/student/login',data={'username': 'R1', 'password': 'pass1'})
    token = login.json()['access_token']

    return {'Authorization': f'Bearer {token}'}

@pytest.fixture
def admin_headers(client):
    with SessionLocal() as db:
        db.add(Admin(name='admin', email='admin@gmail.com', password=hasher('admin')))
        db.commit()

    login = client.post('/admin/login', data={'username': 'admin@gmail.com', 'password': 'admin'})
    token = login.json()['access_token']

    return {"Authorization" : f"Bearer {token}"}

@pytest.fixture
def faculty_headers(client, admin_headers):
    fac_signup = client.post(
        '/faculty/signup',
        json={'name': 'fac1', 'password': 'faculty', 'email': 'faculty@gmail.com'}
        )
    adm_approval = client.patch(f"/admin/{fac_signup.json()['id']}",
        json={'status': 'accepted'}, headers=admin_headers)
    fac_login = client.post(f'/faculty/login', data={'username': 'faculty@gmail.com', 'password': 'faculty'})
    fac_token = fac_login.json()['access_token']
    auth, fac_id = {'Authorization': f"Bearer {fac_token}"}, adm_approval.json()['id']
    return auth, fac_id

@pytest.fixture
def make_faculty(client, admin_headers):
    def _make(email, password='pass1'):
        fac_signup = client.post(
            '/faculty/signup',
            json={'name': 'fac', 'password': password, 'email': email}
        )
        adm_approval = client.patch(
            f"/admin/{fac_signup.json()['id']}",
            json={'status': 'accepted'},
            headers=admin_headers
        )
        fac_login = client.post(
            f'/faculty/login',
            data={'username': email, 'password': password}
        )
        fac_token = fac_login.json()['access_token']
        auth, fac_id = {'Authorization': f"Bearer {fac_token}"}, adm_approval.json()[
            'id'
        ]
        return auth, fac_id
    return _make



