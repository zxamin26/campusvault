from app.database import SessionLocal
from app.models import Admin
from app.passhash import hasher
from datetime import date

def test_no_token_gets_401(client):
    r = client.get('admin/faculty')
    assert r.status_code == 401

def test_student_token_gets_rejected_on_faculty_route(client, student_headers):

    r = client.get('projects/1/apps', headers=student_headers)
    assert r.status_code == 403

def test_admin_route_rejects_student_token(client,student_headers):

    r = client.patch('/admin/1', headers=student_headers)
    assert r.status_code == 403

def test_pending_faculty_login_rejected(client):

    client.post("/faculty/signup", json={"name": "fac", "password": "pass1", "email": 'fac@gmail.com'})

    r = client.post("/faculty/login", data={'username': 'fac@gmail.com', 'password': 'pass1'})
    assert r.status_code == 403

def test_accepted_faculty_login_allowed(client, admin_headers):
    x = client.post(
        "/faculty/signup",
        json={"name": "fac", "password": "pass1", "email": 'fac@gmail.com'}
    )
    assert x.status_code == 201
    assert x.json()['status'] == 'pending'

    approval = client.patch(f"/admin/{x.json()['id']}", json={'status': 'accepted'}, headers=admin_headers)
    assert approval.status_code == 200
    assert approval.json()['status'] == 'accepted'

    r = client.post('/faculty/login', data={'username': 'fac@gmail.com', 'password': 'pass1'})
    assert r.status_code == 200
    assert 'access_token' in r.json()

def test_rejected_faculty_token_denied(client, admin_headers, faculty_headers):
    fac_auth, fac_id = faculty_headers

    faculty_login_check = client.get('/projects/1/apps', headers=fac_auth)
    assert faculty_login_check.status_code == 404

    revoke_faculty = client.patch(f'/admin/{fac_id}', json={'status': 'rejected'}, headers=admin_headers)
    assert revoke_faculty.json()['status'] == 'rejected'

    after = client.get('/projects/1/apps', headers=fac_auth)
    assert after.status_code == 403
    assert 'not approved' in after.json()['detail']

def test_facb_cant_access_faca_projects(client, make_faculty):
    a_headers, a_id = make_faculty('a@gmail.com')
    b_headers, b_id = make_faculty('b@gmail.com')
    assert a_id != b_id

    project_by_a = client.post('/projects/',
        json={'title': 'tit','description': 'desc',
            'requirements': 'reqs', 'semester': 1,
            'deadline': date.today().isoformat()}, headers=a_headers)

    assert project_by_a.status_code == 200

    faca_project_id = project_by_a.json()['id']

    facb_tries_to_access_faca_apps = client.get(f'/projects/{faca_project_id}/apps', headers=b_headers)
    assert facb_tries_to_access_faca_apps.status_code == 403
    assert facb_tries_to_access_faca_apps.json()['detail'] == 'Not your project'

    faca_can_access_faca_apps = client.get(f'/projects/{faca_project_id}/apps', headers=a_headers)
    assert faca_can_access_faca_apps.status_code == 200

def test_facb_cant_accept_faca_apps(client, make_faculty, student_headers):
    a_headers, a_id = make_faculty('a@gmail.com')
    b_headers, b_id = make_faculty('b@gmail.com')

    project_by_a = client.post(
        '/projects/',
        json={
            'title': 'tit', 'description': 'desc',
            'requirements': 'reqs', 'semester': 1,
            'deadline': date.today().isoformat()
        }, headers=a_headers
    )
    faca_project_id = project_by_a.json()['id']

    student_applies_for_faca_project = client.post(f'/projects/{faca_project_id}/apply',
    headers=student_headers)
    app_id = student_applies_for_faca_project.json()['id']
    faca_projects_apps = client.get(f'/projects/{faca_project_id}/apps', headers=a_headers)
    assert student_applies_for_faca_project.status_code == 201
    assert faca_projects_apps.json()[0]['status'] == 'pending'

    facb_cant_accept_faca_apps = client.patch(f'/apps/{app_id}',
        json={'status': 'accepted'}, headers=b_headers)
    assert facb_cant_accept_faca_apps.status_code == 403
    assert facb_cant_accept_faca_apps.json()['detail'] == 'Ownership error'
    assert student_applies_for_faca_project.json()['status'] == 'pending'

    faca_accepts_apps = client.patch(f'/apps/{app_id}',
        json={'status': 'accepted'}, headers=a_headers)
    assert faca_accepts_apps.status_code == 200
    assert faca_accepts_apps.json()['status'] == 'accepted'

def test_same_rollno_doesnt_crash(client):
    student1 = client.post('/student/signup',json={'rollno': 'R1', 'password': 'pass1', 'semester': 1})
    assert student1.status_code == 201

    student2 = client.post('/student/signup',json={'rollno': 'R1', 'password': 'pass1', 'semester': 1})
    assert student2.status_code == 409
