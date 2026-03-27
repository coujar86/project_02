-- KEYS[1]: like_count_key
-- ARGV[1]: delta (+1 또는 -1)
-- ARGV[2]: expire_seconds


if redis.call("EXISTS", KEYS[1]) == 1 then
    local new_val = redis.call("INCRBY", KEYS[1], ARGV[1])
    redis.call("EXPIRE", KEYS[1], ARGV[2])
    return new_val
else
    return nil
end