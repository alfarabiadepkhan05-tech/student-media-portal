#!/usr/bin/env bash
set -euo pipefail
if [ "$#" -ne 1 ]; then
  echo "Usage: ./scripts/restore.sh backups/backup_file.sql"
  exit 1
fi
cd "$(dirname "$0")/.."
set -a
source .env
set +a
cat "$1" | docker compose exec -T db psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"
echo "Restore completed from $1"
