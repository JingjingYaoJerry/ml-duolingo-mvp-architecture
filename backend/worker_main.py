"""
RQ worker entrypoint for async grading jobs (optional; API grades synchronously in MVP).

Run: python worker_main.py
Requires Redis at REDIS_URL.
"""

import os

import redis
from rq import Connection, Worker

from app.config import settings


def main() -> None:
    url = os.environ.get("REDIS_URL", settings.redis_url)
    conn = redis.from_url(url)
    with Connection(conn):
        w = Worker(["ml_grading"])
        w.work()


if __name__ == "__main__":
    main()
