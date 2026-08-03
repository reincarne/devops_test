FROM python:3.11.15-slim-trixie AS builder

WORKDIR /app
COPY requirements.txt .
RUN python -m venv /opt/venv \
    && /opt/venv/bin/pip install --no-cache-dir -r requirements.txt

FROM python:3.11.15-slim-trixie

RUN useradd --create-home --uid 10001 worker \
    && mkdir -p /var/log/worker \
    && chown worker:worker /var/log/worker

WORKDIR /app
COPY --from=builder /opt/venv /opt/venv
COPY worker.py .

ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1

USER worker
EXPOSE 5001

CMD ["python", "worker.py"]
