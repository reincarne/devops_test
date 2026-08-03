import json
import os
import time

import redis
import requests
from flask import Flask

app = Flask(__name__)

TASK_TRANSPORT = os.environ.get("TASK_TRANSPORT", "http")
WORKER_URL = os.environ.get("WORKER_URL", "http://worker:5001/process")
REDIS_HOST = os.environ.get("REDIS_HOST", "redis")
REDIS_PORT = int(os.environ.get("REDIS_PORT", "6379"))
TASK_QUEUE = "tasks"

redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)


@app.route("/")
def home():
    return "App is running"


@app.route("/task")
def send_task():
    if TASK_TRANSPORT == "redis":
        try:
            task = json.dumps({"task": "process", "queued_at": time.time()})
            redis_client.rpush(TASK_QUEUE, task)
            return "Task queued via Redis"
        except redis.exceptions.RedisError as exc:
            return f"Error queueing task via Redis: {exc}", 502
    try:
        r = requests.get(WORKER_URL, timeout=5)
        return f"Worker response: {r.text}"
    except requests.RequestException as exc:
        return f"Error contacting worker: {exc}", 502


app.run(host="0.0.0.0", port=5000)
