import pytest


async def _signup_and_login(client, user_payload):
    signup_res = await client.post("/users/signup", json=user_payload)
    assert signup_res.status_code == 200
    login_res = await client.post(
        "/users/login",
        json={"email": user_payload["email"], "password": user_payload["password"]},
    )
    assert login_res.status_code == 200


async def _create_vote_and_like(client, topic_id, vote_index):
    create_vote_res = await client.post(
        "/votes",
        json={"topic_id": topic_id, "vote_index": vote_index},
    )
    assert create_vote_res.status_code == 200

    vote_body = create_vote_res.json()
    assert vote_body["topic_id"] == topic_id
    assert vote_body["vote_index"] == vote_index
    assert "vote_id" in vote_body
    assert "user_id" in vote_body

    like_res = await client.put(f"/likes/topic/{topic_id}")
    assert like_res.status_code == 200
    assert like_res.json() is True


@pytest.mark.asyncio
async def test_create_unauthorized(client, topic_payload):
    res = await client.post("/topics", json=topic_payload)
    assert res.status_code == 401


@pytest.mark.asyncio
async def test_create_failed(client, user_payload, topic_payload):
    await _signup_and_login(client, user_payload)

    # invalid vote_options
    lt_two_res = await client.post(
        "/topics", json={**topic_payload, "vote_options": ["c1"]}
    )
    assert lt_two_res.status_code == 422

    gt_four_res = await client.post(
        "/topics",
        json={**topic_payload, "vote_options": ["c1", "c2", "c3", "c4", "c5"]},
    )
    assert gt_four_res.status_code == 422


@pytest.mark.asyncio
async def test_create_and_read(client, user_payload, topic_payload):
    await _signup_and_login(client, user_payload)

    # create topic
    create_topic_res = await client.post("/topics", json=topic_payload)
    assert create_topic_res.status_code == 200

    topic_body = create_topic_res.json()
    topic_id = topic_body["topic_id"]
    assert topic_body["title"] == topic_payload["title"]
    assert topic_body["description"] == topic_payload["description"]
    assert topic_body["vote_options"] == topic_payload["vote_options"]
    assert topic_body["category"] == topic_payload["category"]

    await _create_vote_and_like(client, topic_id, 0)

    # read detail
    detail_res = await client.get(f"/topics/{topic_id}")
    assert detail_res.status_code == 200

    detail = detail_res.json()
    assert detail["topic_id"] == topic_id
    assert detail["vote_options"] == topic_payload["vote_options"]

    assert detail["like_count"] == 1
    assert detail["vote_results"] == {"0": 1, "1": 0}

    # read list
    list_res = await client.get("/topics")
    assert list_res.status_code == 200

    # read count
    count_res = await client.get("/topics/count")
    assert count_res.status_code == 200
    assert isinstance(count_res.json(), int)


@pytest.mark.asyncio
async def test_read_multi_user(client, user_payload, topic_payload):
    await _signup_and_login(client, user_payload)

    # create topic
    create_topic_res = await client.post("/topics", json=topic_payload)
    assert create_topic_res.status_code == 200

    topic_body = create_topic_res.json()
    topic_id = topic_body["topic_id"]

    await _create_vote_and_like(client, topic_id, 0)

    # second user
    second_user = {
        "username": "test2",
        "email": "test2@example.com",
        "password": "qwerty",
    }
    client.cookies.clear()
    await _signup_and_login(client, second_user)

    await _create_vote_and_like(client, topic_id, 0)

    detail_res = await client.get(f"/topics/{topic_id}")
    assert detail_res.status_code == 200

    detail = detail_res.json()
    assert detail["like_count"] == 2
    assert detail["vote_results"] == {"0": 2, "1": 0}

    # third user
    third_user = {
        "username": "test3",
        "email": "test3@example.com",
        "password": "qwerty",
    }
    client.cookies.clear()
    await _signup_and_login(client, third_user)

    await _create_vote_and_like(client, topic_id, 1)

    detail_res = await client.get(f"/topics/{topic_id}")
    assert detail_res.status_code == 200

    detail = detail_res.json()
    assert detail["like_count"] == 3
    assert detail["vote_results"] == {"0": 2, "1": 1}
