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
        json={
            "email": email,
            "password": "TestPass123!",
        },
    )

    assert response.status_code == 200
    return response.json()["access_token"]


def auth_header(token):
    return {"Authorization": f"Bearer {token}"}


def create_classroom(client, teacher_token):
    return client.post(
        "/classrooms/",
        headers=auth_header(teacher_token),
        json={
            "class_name": "AI and Machine Learning",
            "subject": "Artificial Intelligence",
        },
    )


def test_student_can_submit_monitoring_record(client):
    teacher_token = register_and_login(
        client, "teacher", "monitor.teacher1@test.com"
    )

    classroom = create_classroom(client, teacher_token)
    classroom_id = classroom.json()["id"]

    student_token = register_and_login(
        client, "student", "monitor.student1@test.com", "MON001"
    )

    join_response = client.post(
        "/memberships/join",
        headers=auth_header(student_token),
        json={"class_code": classroom.json()["class_code"]},
    )

    assert join_response.status_code == 201

    response = client.post(
        f"/monitoring/{classroom_id}",
        headers=auth_header(student_token),
        json={
            "attention": 85,
            "distraction_status": "Focused",
            "warning_count": 0,
        },
    )

    assert response.status_code == 201
    assert response.json()["attention"] == 85
    assert response.json()["distraction_status"] == "Focused"
    assert response.json()["warning_count"] == 0


def test_student_cannot_submit_without_joining(client):
    teacher_token = register_and_login(
        client, "teacher", "monitor.teacher2@test.com"
    )

    classroom = create_classroom(client, teacher_token)

    student_token = register_and_login(
        client, "student", "monitor.student2@test.com", "MON002"
    )

    response = client.post(
        f"/monitoring/{classroom.json()['id']}",
        headers=auth_header(student_token),
        json={
            "attention": 70,
            "distraction_status": "Focused",
            "warning_count": 0,
        },
    )

    assert response.status_code == 403


def test_student_cannot_submit_to_invalid_classroom(client):
    student_token = register_and_login(
        client, "student", "monitor.student3@test.com", "MON003"
    )

    response = client.post(
        "/monitoring/999",
        headers=auth_header(student_token),
        json={
            "attention": 70,
            "distraction_status": "Focused",
            "warning_count": 0,
        },
    )

    assert response.status_code == 404


def test_teacher_can_view_classroom_monitoring(client):
    teacher_token = register_and_login(
        client, "teacher", "monitor.teacher3@test.com"
    )

    classroom = create_classroom(client, teacher_token)
    classroom_id = classroom.json()["id"]

    student_token = register_and_login(
        client, "student", "monitor.student4@test.com", "MON004"
    )

    client.post(
        "/memberships/join",
        headers=auth_header(student_token),
        json={"class_code": classroom.json()["class_code"]},
    )

    client.post(
        f"/monitoring/{classroom_id}",
        headers=auth_header(student_token),
        json={
            "attention": 90,
            "distraction_status": "Focused",
            "warning_count": 0,
        },
    )

    response = client.get(
        f"/monitoring/classroom/{classroom_id}",
        headers=auth_header(teacher_token),
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["attention"] == 90


def test_student_cannot_view_teacher_monitoring_endpoint(client):
    student_token = register_and_login(
        client, "student", "monitor.student5@test.com", "MON005"
    )

    response = client.get(
        "/monitoring/classroom/1",
        headers=auth_header(student_token),
    )

    assert response.status_code == 403


def test_teacher_cannot_submit_monitoring_record(client):
    teacher_token = register_and_login(
        client, "teacher", "monitor.teacher4@test.com"
    )

    response = client.post(
        "/monitoring/1",
        headers=auth_header(teacher_token),
        json={
            "attention": 80,
            "distraction_status": "Focused",
            "warning_count": 0,
        },
    )

    assert response.status_code == 403


def test_invalid_monitoring_values_are_rejected(client):
    student_token = register_and_login(
        client, "student", "monitor.student6@test.com", "MON006"
    )

    response = client.post(
        "/monitoring/1",
        headers=auth_header(student_token),
        json={
            "attention": 150,
            "distraction_status": "Unknown",
            "warning_count": -1,
        },
    )

    assert response.status_code == 422
    