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


@pytest.fixture
def vote_payload():
    return {"topic_id": 1, "vote_index": 0}


@pytest.fixture
def comment_payload():
    return {"topic_id": 1, "content": "test"}


@pytest.fixture
def reply_payload():
    return {"comment_id": 1, "content": "test"}
