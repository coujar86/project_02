import pytest


async def _signup_and_login(client, user_payload):
    signup_res = await client.post("/users/signup", json=user_payload)
    assert signup_res.status_code == 200
    login_res = await client.post(
        "/users/login",
        json={"email": user_payload["email"], "password": user_payload["password"]},
    )
    assert login_res.status_code == 200


async def _create_topic_comment_reply(
    client, topic_payload, comment_payload, reply_payload
):
    topic_res = await client.post("/topics", json=topic_payload)
    assert topic_res.status_code == 200
    topic_id = topic_res.json()["topic_id"]

    comment_res = await client.post(
        "/comments", json={**comment_payload, "topic_id": topic_id}
    )
    assert comment_res.status_code == 200
    comment_id = comment_res.json()["comment_id"]

    reply_res = await client.post(
        "/replies", json={**reply_payload, "comment_id": comment_id}
    )
    assert reply_res.status_code == 200
    reply_id = reply_res.json()["reply_id"]

    return topic_id, comment_id, reply_id


@pytest.mark.asyncio
async def test_like_unauthorized(client):
    for path in ("/likes/topic/1", "/likes/comment/1", "/likes/reply/1"):
        res = await client.put(path)
        assert res.status_code == 401


@pytest.mark.asyncio
async def test_like_toggle(
    client, user_payload, topic_payload, comment_payload, reply_payload
):
    await _signup_and_login(client, user_payload)
    topic_id, comment_id, reply_id = await _create_topic_comment_reply(
        client, topic_payload, comment_payload, reply_payload
    )

    paths = [
        f"/likes/topic/{topic_id}",
        f"/likes/comment/{comment_id}",
        f"/likes/reply/{reply_id}",
    ]

    for path in paths:
        res1 = await client.put(path)
        assert res1.status_code == 200
        assert res1.json() is True

        res2 = await client.put(path)
        assert res2.status_code == 200
        assert res2.json() is False

        res3 = await client.put(path)
        assert res3.status_code == 200
        assert res3.json() is True
