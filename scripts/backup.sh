#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p backups
set -a
source .env
set +a
STAMP="$(date +%Y%m%d_%H%M%S)"
docker compose exec -T db pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB" > "backups/student_media_${STAMP}.sql"
echo "Backup created: backups/student_media_${STAMP}.sql"
