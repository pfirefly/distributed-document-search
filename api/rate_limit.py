import redis
import time

redis_client = redis.Redis(host="redis", port=6379, decode_responses=True)

def check_rate_limit(tenant_id: str, limit=100):
    key = f"rate:{tenant_id}:{int(time.time())}"
    count = redis_client.incr(key)
    redis_client.expire(key, 1)
    if count > limit:
        raise Exception("Rate limit exceeded")
