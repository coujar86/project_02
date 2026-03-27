import pytest


@pytest.fixture
def user_payload():
    return {"username": "test", "email": "test@example.com", "password": "qwerty"}


@pytest.fixture
def topic_payload():
    return {
        "title": "test",
        "description": "test description",
        "category": "기타",
        "vote_options": ["c1", "c2"],
        "expires_at": None,
    }
