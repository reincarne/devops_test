import logging
import os
import threading
import time

import redis
from flask import Flask

LOG_DIR = os.environ.get("LOG_DIR", "/var/log/worker")
REDIS_HOST = os.environ.get("REDIS_HOST", "redis")
REDIS_PORT = int(os.environ.get("REDIS_PORT", "6379"))
TASK_QUEUE = "tasks"

logger = logging.getLogger("worker")
logger.setLevel(logging.INFO)
stream_handler = logging.StreamHandler()
stream_handler.setFormatter(logging.Formatter("%(message)s"))
logger.addHandler(stream_handler)
try:
    os.makedirs(LOG_DIR, exist_ok=True)
    file_handler = logging.FileHandler(os.path.join(LOG_DIR, "worker.log"))
    file_handler.setFormatter(logging.Formatter("%(asctime)s %(message)s"))
    logger.addHandler(file_handler)
except OSError as exc:
    # A root-owned bind mount can make LOG_DIR unwritable; keep stdout logging.
    logger.warning("File logging disabled: %s", exc)

app = Flask(__name__)


def process_task():
    logger.info("Worker received task")
    logger.info("Processing task...")
    logger.info("Task completed")


@app.route("/process")
def process():
    process_task()
    return "Task completed"


@app.route("/health")
def health():
    return "OK"


def consume_tasks():
    client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)
    redis_down = False
    while True:
        try:
            item = client.blpop(TASK_QUEUE, timeout=5)
            if redis_down:
                logger.info("Reconnected to Redis")
                redis_down = False
            if item is not None:
                process_task()
        except redis.exceptions.RedisError as exc:
            if not redis_down:
                logger.warning("Redis unavailable, retrying: %s", exc)
                redis_down = True
            time.sleep(2)


threading.Thread(target=consume_tasks, daemon=True).start()
app.run(host="0.0.0.0", port=5001)
