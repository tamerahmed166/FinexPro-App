import functools
import json
import logging
import asyncio
from typing import Optional
from sqlalchemy.orm import Session

try:
    import redis
    REDIS_URL = "redis://localhost:6379/0"
    redis_client = redis.from_url(REDIS_URL, decode_responses=True)
    redis_client.ping()
    HAS_REDIS = True
except Exception:
    HAS_REDIS = False
    redis_client = {} # Fallback
    logging.warning("Redis not available. Using in-memory fallback for caching.")

def get_cached(key: str) -> Optional[str]:
    if HAS_REDIS:
        return redis_client.get(key)
    return redis_client.get(key) if isinstance(redis_client, dict) else None

def set_cached(key: str, value: str, expire: int = 3600):
    if HAS_REDIS:
        redis_client.setex(key, expire, value)
    elif isinstance(redis_client, dict):
        redis_client[key] = value

def cache_response(expire: int = 3600):
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            # Exclude non-serializable objects from cache key (like DB sessions)
            clean_kwargs = {k: v for k, v in kwargs.items() if not isinstance(v, (Session, object))}
            # For simplicity in this demo, we just use a basic key
            cache_key = f"cache:{func.__name__}:{str(args)}:{str(list(clean_kwargs.keys()))}"
            
            cached_data = get_cached(cache_key)
            if cached_data:
                return json.loads(cached_data)
            
            result = await func(*args, **kwargs) if asyncio.iscoroutinefunction(func) else func(*args, **kwargs)
            
            try:
                set_cached(cache_key, json.dumps(result), expire)
            except Exception:
                pass
                
            return result
        return wrapper
    return decorator
