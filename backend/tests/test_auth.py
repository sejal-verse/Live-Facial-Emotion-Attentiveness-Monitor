import pytest


def test_health_check(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "database": "connected",
    }


def test_student_registration(client):
    response = client.post(
        "/auth/register",
        json={
            "email": "student.test@example.com",
            "password": "TestPass123!",
            "role": "student",
            "full_name": "Test Student",
            "roll_number": "TEST001",
            "department": "CSE AIML",
            "semester": 3,
            "phone": "9999999999",
        },
    )

    assert response.status_code == 201
    assert response.json()["email"] == "student.test@example.com"
    assert response.json()["role"] == "student"
    assert "password_hash" not in response.json()


def test_duplicate_registration(client):
    payload = {
        "email": "duplicate@example.com",
        "password": "TestPass123!",
        "role": "student",
        "full_name": "Test Student",
        "roll_number": "DUP001",
    }

    first_response = client.post("/auth/register", json=payload)
    second_response = client.post("/auth/register", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_login_success(client):
    client.post(
        "/auth/register",
        json={
            "email": "login.test@example.com",
            "password": "TestPass123!",
            "role": "student",
            "full_name": "Login Student",
            "roll_number": "LOGIN001",
        },
    )

    response = client.post(
        "/auth/login",
        json={
            "email": "login.test@example.com",
            "password": "TestPass123!",
        },
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


def test_login_invalid_password(client):
    client.post(
        "/auth/register",
        json={
            "email": "invalid.test@example.com",
            "password": "TestPass123!",
            "role": "student",
            "full_name": "Invalid Login Student",
            "roll_number": "INVALID001",
        },
    )

    response = client.post(
        "/auth/login",
        json={
            "email": "invalid.test@example.com",
            "password": "WrongPass123!",
        },
    )

    assert response.status_code == 401


def test_authenticated_user_profile(client):
    client.post(
        "/auth/register",
        json={
            "email": "profile.test@example.com",
            "password": "TestPass123!",
            "role": "student",
            "full_name": "Profile Student",
            "roll_number": "PROFILE001",
        },
    )

    login_response = client.post(
        "/auth/login",
        json={
            "email": "profile.test@example.com",
            "password": "TestPass123!",
        },
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["email"] == "profile.test@example.com"
    assert response.json()["role"] == "student"


def test_profile_requires_authentication(client):
    response = client.get("/auth/me")

    assert response.status_code == 401
    
@pytest.mark.parametrize(
    "field,value",
    [
        ("full_name", "   "),
        ("semester", True),
        ("roll_number", "R" * 51),
    ],
)
def test_registration_rejects_invalid_profile_fields(client, field, value):
    payload = {
        "email": f"validation.{field}@example.com",
        "password": "TestPass123!",
        "role": "student",
        "full_name": "Validation Student",
        "roll_number": "VALID001",
        "semester": 3,
    }

    payload[field] = value

    response = client.post("/auth/register", json=payload)

    assert response.status_code == 422
    