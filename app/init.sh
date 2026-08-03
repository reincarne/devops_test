#!/usr/bin/env bash
set -euo pipefail

echo "Running initialization script..."

WORKER_HOST="${WORKER_HOST:-worker}"
WORKER_PORT="${WORKER_PORT:-5001}"
REDIS_HOST="${REDIS_HOST:-redis}"
REDIS_PORT="${REDIS_PORT:-6379}"
WAIT_TIMEOUT="${WAIT_TIMEOUT:-30}"

wait_for() {
    local host="$1" port="$2" deadline=$((SECONDS + WAIT_TIMEOUT))
    until (exec 3<>"/dev/tcp/${host}/${port}") 2>/dev/null; do
        if ((SECONDS >= deadline)); then
            echo "Timed out after ${WAIT_TIMEOUT}s waiting for ${host}:${port}" >&2
            exit 1
        fi
        sleep 1
    done
    echo "${host}:${port} is reachable"
}

wait_for "$WORKER_HOST" "$WORKER_PORT"
if [[ "${TASK_TRANSPORT:-http}" == "redis" ]]; then
    wait_for "$REDIS_HOST" "$REDIS_PORT"
fi
