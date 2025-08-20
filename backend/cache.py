from datetime import datetime, timedelta
from typing import Optional, Any

cache = {}
CACHE_DURATION = timedelta(minutes=30)

def get_from_cache(key: str) -> Optional[Any]:
    """Get cached result if still valid"""
    if key in cache:
        data, timestamp = cache[key]
        if datetime.now() - timestamp < CACHE_DURATION:
            return data
    return None

def set_cache(key: str, data: Any) -> None:
    """Cache result with timestamp"""
    cache[key] = (data, datetime.now())