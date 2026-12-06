#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
docker compose ps
echo "Health endpoint:"
curl --fail --silent --show-error http://localhost:5000/health
echo
