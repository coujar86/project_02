import pytest


async def _signup_and_login(client, user_payload):
    signup_res = await client.post("/users/signup", json=user_payload)
    assert signup_res.status_code == 200
    login_res = await client.post(
        "/users/login",
        json={"email": user_payload["email"], "password": user_payload["password"]},
    )
    assert login_res.status_code == 200


async def _create_topic_and_comment(client, topic_payload, comment_payload):
    topic_res = await client.post("/topics", json=topic_payload)
    assert topic_res.status_code == 200
    topic_id = topic_res.json()["topic_id"]

    comment_res = await client.post(
        "/comments", json={**comment_payload, "topic_id": topic_id}
    )
    assert comment_res.status_code == 200
    return comment_res.json()["comment_id"]


@pytest.mark.asyncio
async def test_create_unauthorized(client, reply_payload):
    res = await client.post("/replies", json=reply_payload)
    assert res.status_code == 401


@pytest.mark.asyncio
async def test_crud(
    client, user_payload, topic_payload, comment_payload, reply_payload
):
    await _signup_and_login(client, user_payload)
    comment_id = await _create_topic_and_comment(client, topic_payload, comment_payload)

    # create
    create_res = await client.post(
        "/replies", json={**reply_payload, "comment_id": comment_id}
    )
    assert create_res.status_code == 200

    body = create_res.json()
    reply_id = body["reply_id"]
    assert body["comment_id"] == comment_id
    assert body["content"] == reply_payload["content"]
    assert body["username"] == user_payload["username"]

    # update
    update_content = "update-test"
    update_res = await client.put(
        f"/replies/{reply_id}",
        json={"content": update_content},
    )
    assert update_res.status_code == 200
    assert update_res.json()["content"] == update_content

    # delete
    delete_res = await client.delete(f"/replies/{reply_id}")
    assert delete_res.status_code == 200


@pytest.mark.asyncio
async def test_forbidden(
    client, user_payload, topic_payload, comment_payload, reply_payload
):
    await _signup_and_login(client, user_payload)
    comment_id = await _create_topic_and_comment(client, topic_payload, comment_payload)

    # create (user: test)
    create_res = await client.post(
        "/replies",
        json={**reply_payload, "comment_id": comment_id},
    )
    assert create_res.status_code == 200
    reply_id = create_res.json()["reply_id"]

    # login switch (user: other)
    await _signup_and_login(
        client,
        {"username": "other", "email": "other@example.com", "password": "qwerty"},
    )

    # update (user: other)
    forbidden_update_res = await client.put(
        f"/replies/{reply_id}",
        json={"content": "not allowed"},
    )
    assert forbidden_update_res.status_code == 403
    assert forbidden_update_res.json()["detail"] == "잘못된 접근입니다."

    # delete (user: other)
    forbidden_delete_res = await client.delete(f"/replies/{reply_id}")
    assert forbidden_delete_res.status_code == 403
    assert forbidden_delete_res.json()["detail"] == "잘못된 접근입니다."


@pytest.mark.asyncio
async def test_not_found(client, user_payload):
    await _signup_and_login(client, user_payload)
    nf_reply_id = 999999

    # update
    nf_update_res = await client.put(
        f"/replies/{nf_reply_id}", json={"content": "not found"}
    )
    assert nf_update_res.status_code == 404
    assert nf_update_res.json()["detail"] == "답글을 찾을 수 없습니다."

    # delete
    nf_delete_res = await client.delete(f"/replies/{nf_reply_id}")
    assert nf_delete_res.status_code == 404
    assert nf_delete_res.json()["detail"] == "답글을 찾을 수 없습니다."
