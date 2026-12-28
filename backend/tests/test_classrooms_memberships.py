def register_and_login(client, role, email, roll_number=None):
    payload = {
        "email": email,
        "password": "TestPass123!",
        "role": role,
        "full_name": "Test User",
        "department": "CSE AIML",
    }

    if role == "student":
        payload["roll_number"] = roll_number

    client.post("/auth/register", json=payload)

    response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": "TestPass123!",
        },
    )

    return response.json()["access_token"]


def auth_header(token):
    return {"Authorization": f"Bearer {token}"}


def test_teacher_can_create_classroom(client):
    token = register_and_login(
        client, "teacher", "teacher1@test.com"
    )

    response = client.post(
        "/classrooms/",
        headers=auth_header(token),
        json={
            "class_name": "AI and Machine Learning",
            "subject": "Artificial Intelligence",
        },
    )

    assert response.status_code == 201
    assert response.json()["class_name"] == "AI and Machine Learning"
    assert response.json()["subject"] == "Artificial Intelligence"
    assert response.json()["class_code"].startswith("CLASS-")


def test_student_cannot_create_classroom(client):
    token = register_and_login(
        client, "student", "student1@test.com", "ST001"
    )

    response = client.post(
        "/classrooms/",
        headers=auth_header(token),
        json={
            "class_name": "AI and Machine Learning",
            "subject": "Artificial Intelligence",
        },
    )

    assert response.status_code == 403


def test_teacher_can_list_classrooms(client):
    token = register_and_login(
        client, "teacher", "teacher2@test.com"
    )

    client.post(
        "/classrooms/",
        headers=auth_header(token),
        json={
            "class_name": "Python Programming",
            "subject": "Python",
        },
    )

    response = client.get(
        "/classrooms/",
        headers=auth_header(token),
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["class_name"] == "Python Programming"


def test_student_can_join_classroom(client):
    teacher_token = register_and_login(
        client, "teacher", "teacher3@test.com"
    )

    classroom_response = client.post(
        "/classrooms/",
        headers=auth_header(teacher_token),
        json={
            "class_name": "Database Management",
            "subject": "DBMS",
        },
    )

    class_code = classroom_response.json()["class_code"]

    student_token = register_and_login(
        client, "student", "student2@test.com", "ST002"
    )

    response = client.post(
        "/memberships/join",
        headers=auth_header(student_token),
        json={"class_code": class_code},
    )

    assert response.status_code == 201
    assert response.json()["classroom_id"] == classroom_response.json()["id"]


def test_student_cannot_join_same_classroom_twice(client):
    teacher_token = register_and_login(
        client, "teacher", "teacher4@test.com"
    )

    classroom_response = client.post(
        "/classrooms/",
        headers=auth_header(teacher_token),
        json={
            "class_name": "Computer Networks",
            "subject": "Networking",
        },
    )

    class_code = classroom_response.json()["class_code"]

    student_token = register_and_login(
        client, "student", "student3@test.com", "ST003"
    )

    first_response = client.post(
        "/memberships/join",
        headers=auth_header(student_token),
        json={"class_code": class_code},
    )

    second_response = client.post(
        "/memberships/join",
        headers=auth_header(student_token),
        json={"class_code": class_code},
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 201
    assert first_response.json()["id"] == second_response.json()["id"]


def test_student_cannot_join_invalid_classroom(client):
    student_token = register_and_login(
        client, "student", "student4@test.com", "ST004"
    )

    response = client.post(
        "/memberships/join",
        headers=auth_header(student_token),
        json={"class_code": "CLASS-INVALID"},
    )

    assert response.status_code == 404


def test_teacher_cannot_join_classroom(client):
    teacher_token = register_and_login(
        client, "teacher", "teacher5@test.com"
    )

    response = client.post(
        "/memberships/join",
        headers=auth_header(teacher_token),
        json={"class_code": "CLASS-INVALID"},
    )

    assert response.status_code == 403
    
def register_and_login(client, role, email, roll_number=None):
    payload = {
        "email": email,
        "password": "TestPass123!",
        "role": role,
        "full_name": "Test User",
        "department": "CSE AIML",
    }

    if role == "student":
        payload["roll_number"] = roll_number

    registration = client.post("/auth/register", json=payload)
    assert registration.status_code == 201

    response = client.post(
        "/auth/login",
        json={"email": email, "password": "TestPass123!"},
    )

    assert response.status_code == 200
    return response.json()["access_token"]


def auth_header(token):
    return {"Authorization": f"Bearer {token}"}


def test_teacher_can_create_classroom(client):
    token = register_and_login(client, "teacher", "teacher1@test.com")

    response = client.post(
        "/classrooms/",
        headers=auth_header(token),
        json={
            "class_name": "AI and Machine Learning",
            "subject": "Artificial Intelligence",
        },
    )

    assert response.status_code == 201
    assert response.json()["class_name"] == "AI and Machine Learning"
    assert response.json()["class_code"].startswith("CLASS-")


def test_student_cannot_create_classroom(client):
    token = register_and_login(
        client, "student", "student1@test.com", "ST001"
    )

    response = client.post(
        "/classrooms/",
        headers=auth_header(token),
        json={
            "class_name": "AI and Machine Learning",
            "subject": "Artificial Intelligence",
        },
    )

    assert response.status_code == 403


def test_teacher_can_list_classrooms(client):
    token = register_and_login(client, "teacher", "teacher2@test.com")

    client.post(
        "/classrooms/",
        headers=auth_header(token),
        json={
            "class_name": "Python Programming",
            "subject": "Python",
        },
    )

    response = client.get(
        "/classrooms/",
        headers=auth_header(token),
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["class_name"] == "Python Programming"


def test_student_can_join_classroom(client):
    teacher_token = register_and_login(client, "teacher", "teacher3@test.com")

    classroom = client.post(
        "/classrooms/",
        headers=auth_header(teacher_token),
        json={
            "class_name": "Database Management",
            "subject": "DBMS",
        },
    )

    class_code = classroom.json()["class_code"]

    student_token = register_and_login(
        client, "student", "student2@test.com", "ST002"
    )

    response = client.post(
        "/memberships/join",
        headers=auth_header(student_token),
        json={"class_code": class_code},
    )

    assert response.status_code == 201
    assert response.json()["classroom_id"] == classroom.json()["id"]


def test_student_cannot_join_same_classroom_twice(client):
    teacher_token = register_and_login(client, "teacher", "teacher4@test.com")

    classroom = client.post(
        "/classrooms/",
        headers=auth_header(teacher_token),
        json={
            "class_name": "Computer Networks",
            "subject": "Networking",
        },
    )

    class_code = classroom.json()["class_code"]

    student_token = register_and_login(
        client, "student", "student3@test.com", "ST003"
    )

    first = client.post(
        "/memberships/join",
        headers=auth_header(student_token),
        json={"class_code": class_code},
    )

    second = client.post(
        "/memberships/join",
        headers=auth_header(student_token),
        json={"class_code": class_code},
    )

    assert first.status_code == 201
    assert second.status_code == 201
    assert first.json()["id"] == second.json()["id"]


def test_student_cannot_join_invalid_classroom(client):
    student_token = register_and_login(
        client, "student", "student4@test.com", "ST004"
    )

    response = client.post(
        "/memberships/join",
        headers=auth_header(student_token),
        json={"class_code": "CLASS-INVALID"},
    )

    assert response.status_code == 404


def test_teacher_cannot_join_classroom(client):
    teacher_token = register_and_login(client, "teacher", "teacher5@test.com")

    response = client.post(
        "/memberships/join",
        headers=auth_header(teacher_token),
        json={"class_code": "CLASS-INVALID"},
    )

    assert response.status_code == 403
    