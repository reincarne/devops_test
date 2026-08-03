#!/usr/bin/env bash
set -euo pipefail

echo "Starting App Container..."
./init.sh
echo "Application started"
exec python app.py
