import asyncio
import pytest

from app.auth.jwt_handler import create_token_context, create_tokens


@pytest.mark.asyncio
async def test_user_not_found(client):
    jti, now, refresh_exp = create_token_context()
    access_token, _ = create_tokens(
        user_id=999999, jti=jti, now=now, refresh_exp=refresh_exp
    )
    res = await client.get("/users/me", cookies={"access_token": access_token})
    assert res.status_code == 404
    assert res.json()["detail"] == "사용자를 찾을 수 없습니다."


@pytest.mark.asyncio
async def test_signup(client):
    # invalid email
    invalid_res = await client.post(
        "/users/signup",
        json={"username": "test_0", "email": "invalid-email", "password": "qwerty"},
    )
    assert invalid_res.status_code == 422

    # signup success
    signup_res = await client.post(
        "/users/signup",
        json={"username": "test_1", "email": "test@example.com", "password": "qwerty"},
    )
    assert signup_res.status_code == 200

    # duplicate username
    dup_name_res = await client.post(
        "/users/signup",
        json={"username": "test_1", "email": "new@example.com", "password": "qwerty"},
    )
    assert dup_name_res.status_code == 400
    assert dup_name_res.json()["detail"] == "이미 사용 중인 사용자 이름입니다."

    # duplicate email
    dup_email_res = await client.post(
        "/users/signup",
        json={"username": "test_2", "email": "test@example.com", "password": "qwerty"},
    )
    assert dup_email_res.status_code == 400
    assert dup_email_res.json()["detail"] == "이미 사용 중인 이메일입니다."


@pytest.mark.asyncio
async def test_login_success(client, user_payload):
    # signup
    signup_res = await client.post("/users/signup", json=user_payload)
    assert signup_res.status_code == 200

    # login
    login_res = await client.post("/users/login", json=user_payload)
    assert login_res.status_code == 200

    cookies = login_res.cookies
    assert "access_token" in cookies
    assert "refresh_token" in cookies

    me_res = await client.get("/users/me")
    assert me_res.status_code == 200

    # logout
    logout_res = await client.post("/users/logout")
    assert logout_res.status_code == 200

    cookies = logout_res.cookies
    assert "access_token" not in cookies
    assert "refresh_token" not in cookies

    me_res = await client.get("/users/me")
    assert me_res.status_code == 401


@pytest.mark.asyncio
async def test_login_failed(client, user_payload):
    signup_res = await client.post("/users/signup", json=user_payload)
    assert signup_res.status_code == 200

    # wrong password
    wrong_pw_res = await client.post(
        "/users/login", json={"email": "test@example.com", "password": "wrong-password"}
    )
    assert wrong_pw_res.status_code == 401
    assert wrong_pw_res.json()["detail"] == "잘못된 이메일 또는 비밀번호입니다."

    # not registered
    not_user_res = await client.post(
        "/users/login", json={"email": "not_user@example.com", "password": "qwerty"}
    )
    assert not_user_res.status_code == 401
    assert not_user_res.json()["detail"] == "잘못된 이메일 또는 비밀번호입니다."


@pytest.mark.asyncio
async def test_refresh(client, user_payload):
    # signup
    signup_res = await client.post("/users/signup", json=user_payload)
    assert signup_res.status_code == 200

    # login
    login_res = await client.post("/users/login", json=user_payload)
    assert login_res.status_code == 200

    # extract old tokens
    old_access_token = str(login_res.cookies["access_token"])
    old_refresh_token = str(login_res.cookies["refresh_token"])

    await asyncio.sleep(1)

    # refresh token rotation
    refresh_res = await client.post("/users/refresh")
    assert refresh_res.status_code == 200
    assert refresh_res.json() == {"status": "refresh success"}

    # extract new tokens
    new_access_token = str(refresh_res.cookies["access_token"])
    new_refresh_token = str(refresh_res.cookies["refresh_token"])

    # check tokens
    assert old_access_token != new_access_token
    assert old_refresh_token != new_refresh_token

    await asyncio.sleep(1)

    # replay refresh
    replay_refresh_res = await client.post(
        "/users/refresh", cookies={"refresh_token": old_refresh_token}
    )
    assert replay_refresh_res.status_code == 401
    assert replay_refresh_res.json()["detail"] == "토큰이 유효하지 않거나 이미 사용됨"


@pytest.mark.asyncio
async def test_refresh_failed(client, user_payload):
    # signup
    signup_res = await client.post("/users/signup", json=user_payload)
    assert signup_res.status_code == 200

    # login
    login_res = await client.post("/users/login", json=user_payload)
    assert login_res.status_code == 200

    await asyncio.sleep(1)

    # refresh token None
    client.cookies.clear()
    invalid_res = await client.post("/users/refresh")
    assert invalid_res.status_code == 401
    assert invalid_res.json()["detail"] == "토큰이 유효하지 않음"

    # verify err
    invalid_token = "invalid_refresh_token"
    invalid_res = await client.post(
        "/users/refresh", cookies={"refresh_token": invalid_token}
    )
    assert invalid_res.status_code == 401
    assert invalid_res.json()["detail"] == "토큰 검증 오류"
