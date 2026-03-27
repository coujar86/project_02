import pytest
from datetime import datetime, timedelta, timezone


async def _signup_and_login(client, user_payload):
    signup_res = await client.post("/users/signup", json=user_payload)
    assert signup_res.status_code == 200
    login_res = await client.post(
        "/users/login",
        json={"email": user_payload["email"], "password": user_payload["password"]},
    )
    assert login_res.status_code == 200


async def _create_topic(client, topic_payload):
    res = await client.post("/topics", json=topic_payload)
    assert res.status_code == 200
    return res.json()["topic_id"]


async def _create_topic_already_expired(client, topic_payload):
    expired_at = datetime.now(timezone.utc) - timedelta(hours=1)
    res = await client.post(
        "/topics", json={**topic_payload, "expires_at": expired_at.isoformat()}
    )
    assert res.status_code == 200
    return res.json()["topic_id"]


@pytest.mark.asyncio
async def test_unauthorized(client, vote_payload):
    # create unauthorized
    res = await client.post("/votes", json=vote_payload)
    assert res.status_code == 401

    # get unauthorized
    me_res = await client.get("/votes/me")
    assert me_res.status_code == 401


@pytest.mark.asyncio
async def test_create_and_read(client, user_payload, topic_payload, vote_payload):
    await _signup_and_login(client, user_payload)
    topic_id = await _create_topic(client, topic_payload)

    # vote create
    create_res = await client.post(
        "/votes",
        json={**vote_payload, "topic_id": topic_id},
    )
    assert create_res.status_code == 200

    body = create_res.json()
    assert body["topic_id"] == topic_id
    assert body["vote_index"] == 0
    assert "vote_id" in body
    assert "user_id" in body

    # read
    me_res = await client.get("/votes/me")
    assert me_res.status_code == 200

    votes = me_res.json()
    assert any(v["topic_id"] == topic_id and v["vote_index"] == 0 for v in votes)


@pytest.mark.asyncio
async def test_vote_duplicate(client, user_payload, topic_payload, vote_payload):
    await _signup_and_login(client, user_payload)
    topic_id = await _create_topic(client, topic_payload)

    # create success
    create_res = await client.post(
        "/votes", json={**vote_payload, "topic_id": topic_id}
    )
    assert create_res.status_code == 200

    # create duplicate
    dup_res = await client.post("/votes", json={**vote_payload, "topic_id": topic_id})
    assert dup_res.status_code == 400
    assert dup_res.json()["detail"] == "이미 투표하셨습니다."


@pytest.mark.asyncio
async def test_vote_failed(client, user_payload, topic_payload, vote_payload):
    await _signup_and_login(client, user_payload)
    topic_id = await _create_topic(client, topic_payload)
    topic_id_expired = await _create_topic_already_expired(client, topic_payload)

    # already expired
    expired_res = await client.post(
        "/votes",
        json={**vote_payload, "topic_id": topic_id_expired},
    )
    assert expired_res.status_code == 403
    assert expired_res.json()["detail"] == "이미 투표가 마감된 토픽입니다."

    # invalid vote_index
    invalid_res = await client.post(
        "/votes",
        json={"topic_id": topic_id, "vote_index": 99},
    )
    assert invalid_res.status_code == 403
    assert invalid_res.json()["detail"] == "잘못된 접근입니다."

    missing_topic_id = 999999

    # not found (post)
    nf_post_res = await client.post(
        "/votes",
        json={"topic_id": missing_topic_id, "vote_index": 0},
    )
    assert nf_post_res.status_code == 404
    assert nf_post_res.json()["detail"] == "해당 토픽을 찾을 수 없습니다."

    # not found (get)
    nf_get_res = await client.get(f"/votes/topic/{missing_topic_id}")
    assert nf_get_res.status_code == 404
    assert nf_get_res.json()["detail"] == "해당 토픽을 찾을 수 없습니다."


@pytest.mark.asyncio
async def test_get_vote_stats(client, user_payload, topic_payload, vote_payload):
    await _signup_and_login(client, user_payload)
    topic_id = await _create_topic(client, topic_payload)

    await client.post("/votes", json=vote_payload)

    res = await client.get(f"/votes/topic/{topic_id}")
    assert res.status_code == 200
