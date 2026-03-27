import pytest
from app.core.cache.topic_cache import TopicCache
from app.core.cache.keys import TopicCacheKey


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
async def test_cache_one(client, fake_redis, user_payload, topic_payload):
    await _signup_and_login(client, user_payload)

    # create topic, comment, like
    create_topic_res = await client.post("/topics", json=topic_payload)
    assert create_topic_res.status_code == 200
    topic_id = create_topic_res.json()["topic_id"]

    await _create_vote_and_like(client, topic_id, 0)

    # topic_data cache miss
    miss_topic = await TopicCache.get_topic_cache(fake_redis, topic_id)
    assert miss_topic is None

    # vote_results cache miss
    miss_vote_results = await TopicCache.get_vote_results_cache(fake_redis, topic_id)
    assert miss_vote_results is None

    # like_count cache miss
    miss_like_count = await TopicCache.get_like_count_cache(fake_redis, topic_id)
    assert miss_like_count is None

    detail_res = await client.get(f"/topics/{topic_id}")
    assert detail_res.status_code == 200
    detail = detail_res.json()

    # cache hit
    assert await fake_redis.exists(TopicCacheKey.topic(topic_id))
    assert await fake_redis.exists(TopicCacheKey.like_count(topic_id))
    assert await fake_redis.exists(TopicCacheKey.vote_results(topic_id))

    # topic_data cache hit
    cached_topic = await TopicCache.get_topic_cache(fake_redis, topic_id)
    assert cached_topic is not None
    assert cached_topic["topic_id"] == topic_id
    assert cached_topic["title"] == topic_payload["title"]
    assert cached_topic["description"] == topic_payload["description"]
    assert cached_topic["category"] == topic_payload["category"]
    assert cached_topic["vote_options"] == topic_payload["vote_options"]
    assert cached_topic["expires_at"] == topic_payload["expires_at"]

    # like_count cache hit
    hit_like_count = await TopicCache.get_like_count_cache(fake_redis, topic_id)
    assert hit_like_count == detail["like_count"] == 1

    # vote_results cache hit
    hit_votes_results = await TopicCache.get_vote_results_cache(fake_redis, topic_id)
    assert hit_votes_results == {0: 1, 1: 0}
    assert detail["vote_results"] == {"0": 1, "1": 0}


@pytest.mark.asyncio
async def test_cache_two(client, fake_redis, user_payload, topic_payload):
    await _signup_and_login(client, user_payload)

    create_topic_res = await client.post("/topics", json=topic_payload)
    assert create_topic_res.status_code == 200
    topic_id = create_topic_res.json()["topic_id"]

    res = await client.get(f"/topics/{topic_id}")
    assert res.status_code == 200

    # like_count cache hit
    hit_like_count = await TopicCache.get_like_count_cache(fake_redis, topic_id)
    assert hit_like_count == 0

    # create like
    like_res = await client.put(f"/likes/topic/{topic_id}")
    assert like_res.status_code == 200
    assert like_res.json() is True

    # fakeredis not supported EVAL -> delete key
    assert await TopicCache.get_like_count_cache(fake_redis, topic_id) is None

    # read
    detail_res = await client.get(f"/topics/{topic_id}")
    detail = detail_res.json()
    assert detail["like_count"] == 1

    # like_count cache hit
    assert await TopicCache.get_like_count_cache(fake_redis, topic_id) == 1


@pytest.mark.asyncio
async def test_cache_three(client, fake_redis, user_payload, topic_payload):
    await _signup_and_login(client, user_payload)

    create_topic_res = await client.post("/topics", json=topic_payload)
    assert create_topic_res.status_code == 200
    topic_id = create_topic_res.json()["topic_id"]

    res = await client.get(f"/topics/{topic_id}")
    assert res.status_code == 200

    # vote_results cache hit
    hit_vote_results = await TopicCache.get_vote_results_cache(fake_redis, topic_id)
    assert hit_vote_results == {0: 0, 1: 0}

    # create vote
    vote_res = await client.post("/votes", json={"topic_id": topic_id, "vote_index": 0})
    assert vote_res.status_code == 200

    assert await TopicCache.get_vote_results_cache(fake_redis, topic_id) is None

    # read
    detail_res = await client.get(f"/topics/{topic_id}")
    detail = detail_res.json()
    assert detail["vote_results"] == {"0": 1, "1": 0}

    # vote_results cache hit
    assert await TopicCache.get_vote_results_cache(fake_redis, topic_id) == {0: 1, 1: 0}
