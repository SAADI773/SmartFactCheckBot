
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db
from app.models import User
from app.security import hash_password


# Separate temporary database for testing
TEST_DATABASE_URL = "sqlite://"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


@pytest.fixture
def client():

    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)


def create_test_user():

    db = TestingSessionLocal()

    user = User(
        username="test_user",
        email="test@example.com",
        hashed_password=hash_password("TestPassword123!")
    )

    db.add(user)
    db.commit()
    db.close()


def test_user_registration(client):

    response = client.post(
        "/auth/register",
        json={
            "username": "new_user",
            "email": "new@example.com",
            "password": "Password123!"
        }
    )

    assert response.status_code == 201
    assert response.json()["username"] == "new_user"


def test_duplicate_registration(client):

    client.post(
        "/auth/register",
        json={
            "username": "new_user",
            "email": "new@example.com",
            "password": "Password123!"
        }
    )

    response = client.post(
        "/auth/register",
        json={
            "username": "another_user",
            "email": "new@example.com",
            "password": "Password123!"
        }
    )

    assert response.status_code == 409


def test_successful_login(client):

    create_test_user()

    response = client.post(
        "/auth/login",
        json={
            "email": "test@example.com",
            "password": "TestPassword123!"
        }
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Login successful."


def test_invalid_login(client):

    create_test_user()

    response = client.post(
        "/auth/login",
        json={
            "email": "test@example.com",
            "password": "WrongPassword123!"
        }
    )

    assert response.status_code == 401


def test_user_session_and_logout(client):

    create_test_user()

    login_response = client.post(
        "/auth/login",
        json={
            "email": "test@example.com",
            "password": "TestPassword123!"
        }
    )

    assert login_response.status_code == 200

    me_response = client.get("/auth/me")

    assert me_response.status_code == 200
    assert me_response.json()["username"] == "test_user"

    logout_response = client.post("/auth/logout")

    assert logout_response.status_code == 200

    me_after_logout = client.get("/auth/me")

    assert me_after_logout.status_code == 401
