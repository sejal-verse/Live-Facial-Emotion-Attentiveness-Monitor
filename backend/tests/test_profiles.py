import pytest


def register_and_login(client, role, email):
    payload = {
        "email": email,
        "password": "TestPass123!",
        "role": role,
        "full_name": "Profile Test User",
        "department": "CSE AIML",
    }

    if role == "student":
        payload["roll_number"] = "PROFILE001"
        payload["semester"] = 3

    registration = client.post(
        "/auth/register",
        json=payload,
    )

    assert registration.status_code == 201

    login = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": "TestPass123!",
        },
    )

    assert login.status_code == 200

    token = login.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


def test_student_can_view_own_profile(client):
    headers = register_and_login(
        client,
        "student",
        "profile.student@test.com",
    )

    response = client.get(
        "/students/me",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["full_name"] == "Profile Test User"
    assert response.json()["roll_number"] == "PROFILE001"
    assert response.json()["semester"] == 3


def test_teacher_can_view_own_profile(client):
    headers = register_and_login(
        client,
        "teacher",
        "profile.teacher@test.com",
    )

    response = client.get(
        "/teachers/me",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["full_name"] == "Profile Test User"


def test_student_cannot_view_teacher_profile(client):
    headers = register_and_login(
        client,
        "student",
        "profile.student2@test.com",
    )

    response = client.get(
        "/teachers/me",
        headers=headers,
    )

    assert response.status_code == 403


def test_teacher_cannot_view_student_profile(client):
    headers = register_and_login(
        client,
        "teacher",
        "profile.teacher2@test.com",
    )

    response = client.get(
        "/students/me",
        headers=headers,
    )

    assert response.status_code == 403


@pytest.mark.parametrize(
    "endpoint",
    [
        "/students/me",
        "/teachers/me",
    ],
)
def test_profile_endpoints_require_authentication(client, endpoint):
    response = client.get(endpoint)

    assert response.status_code == 401
    