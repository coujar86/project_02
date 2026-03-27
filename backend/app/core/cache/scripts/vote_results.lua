-- KEYS[1]: vote_results_key
-- ARGV[1]: vote_index
-- ARGV[2]: expire_seconds


if redis.call("EXISTS", KEYS[1]) == 1 then
    local val = redis.call("HINCRBY", KEYS[1], ARGV[1], 1)
    redis.call("EXPIRE", KEYS[1], ARGV[2])
    return val
else
    return nil
end