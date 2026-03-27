import pytest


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


@pytest.mark.asyncio
async def test_create_unauthorized(client, comment_payload):
    res = await client.post("/comments", json=comment_payload)
    assert res.status_code == 401


@pytest.mark.asyncio
async def test_crud(client, user_payload, topic_payload, comment_payload):
    await _signup_and_login(client, user_payload)
    topic_id = await _create_topic(client, topic_payload)

    # create
    create_res = await client.post(
        "/comments",
        json={**comment_payload, "topic_id": topic_id},
    )
    assert create_res.status_code == 200

    body = create_res.json()
    comment_id = body["comment_id"]
    assert body["topic_id"] == topic_id
    assert body["content"] == comment_payload["content"]
    assert body["username"] == user_payload["username"]

    # read
    list_res = await client.get(f"/comments/by-topic/{topic_id}")
    assert list_res.status_code == 200
    page = list_res.json()
    assert page["topic_id"] == topic_id
    assert page["total_items"] >= 1

    # update
    update_content = "update-test"
    update_res = await client.put(
        f"/comments/{comment_id}",
        json={"content": update_content},
    )
    assert update_res.status_code == 200
    assert update_res.json()["content"] == update_content

    # delete
    delete_res = await client.delete(f"/comments/{comment_id}")
    assert delete_res.status_code == 200

    after = await client.get(f"/comments/by-topic/{topic_id}")
    assert after.status_code == 200


@pytest.mark.asyncio
async def test_forbidden(client, user_payload, topic_payload, comment_payload):
    await _signup_and_login(client, user_payload)
    topic_id = await _create_topic(client, topic_payload)

    # create (user: test)
    create_res = await client.post(
        "/comments",
        json={**comment_payload, "topic_id": topic_id},
    )
    assert create_res.status_code == 200
    comment_id = create_res.json()["comment_id"]

    # login switch (user: other)
    await _signup_and_login(
        client,
        {"username": "other", "email": "other@example.com", "password": "qwerty"},
    )

    # update (user: other)
    forbidden_update_res = await client.put(
        f"/comments/{comment_id}",
        json={"content": "not allowed"},
    )
    assert forbidden_update_res.status_code == 403
    assert forbidden_update_res.json()["detail"] == "잘못된 접근입니다."

    # delete (user: other)
    forbidden_delete_res = await client.delete(f"/comments/{comment_id}")
    assert forbidden_delete_res.status_code == 403
    assert forbidden_delete_res.json()["detail"] == "잘못된 접근입니다."


@pytest.mark.asyncio
async def test_not_found(client, user_payload):
    await _signup_and_login(client, user_payload)
    nf_comment_id = 9999

    # update
    nf_update_res = await client.put(
        f"/comments/{nf_comment_id}", json={"content": "not found"}
    )
    assert nf_update_res.status_code == 404
    assert nf_update_res.json()["detail"] == "댓글을 찾을 수 없습니다."

    # delete
    nf_delete_res = await client.delete(f"/comments/{nf_comment_id}")
    assert nf_delete_res.status_code == 404
    assert nf_delete_res.json()["detail"] == "댓글을 찾을 수 없습니다."
