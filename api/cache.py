import redis
import json

redis_client = redis.Redis(host="redis", port=6379, decode_responses=True)

def get_cache(key: str):
    value = redis_client.get(key)
    return json.loads(value) if value else None

def set_cache(key: str, value, ttl=30):
    redis_client.setex(key, ttl, json.dumps(value))
