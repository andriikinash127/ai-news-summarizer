import logging
import os
import time

import redis


logger = logging.getLogger(__name__)

redis_client = redis.Redis.from_url(
    os.getenv("REDIS_URL", "redis://localhost:6379/0"),
)

RATE_LIMIT_INTERVAL_MS = 5000

RATE_LIMIT_SCRIPT = """
local current_time = redis.call('TIME')
local now = current_time[1] * 1000
    + math.floor(current_time[2] / 1000)

local next_request = tonumber(
    redis.call('GET', KEYS[1]) or 0
)

local request_time = math.max(now, next_request)
local wait_time = request_time - now

local next_slot = request_time + tonumber(ARGV[1])
local ttl = next_slot - now + 60000

redis.call(
    'SET',
    KEYS[1],
    next_slot,
    'PX',
    ttl
)

return wait_time
"""


def wait_for_gemini_request():
    wait_time = redis_client.eval(
        RATE_LIMIT_SCRIPT,
        1,
        "gemini:next_request",
        RATE_LIMIT_INTERVAL_MS,
    )

    if wait_time > 0:
        logger.info(
            "Waiting %.2f seconds before Gemini request",
            wait_time / 1000,
        )
        time.sleep(wait_time / 1000)
