def test_student_signup_and_login(client):
    r = client.post("/student/signup", json={'rollno': 'R1', 'password': 'pass1', 'semester': 1 })

    assert r.status_code == 201
    assert r.json()['rollno'] == 'R1'
    assert 'password' not in r.json()

    r = client.post("/student/login", data={'username': 'R1', 'password': 'pass1'})
    assert r.status_code == 200
    assert 'access_token' in r.json()

def test_wrong_password(client):
    client.post("/student/signup", json={'rollno': 'R1', 'password': 'pass1', 'semester': 1})

    r = client.post("/student/login", data={'username': 'R1', 'password': 'wrongpass'})
    assert r.status_code == 401