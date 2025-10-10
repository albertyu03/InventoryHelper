#!/usr/bin/env bash
set -euo pipefail

# Optional: wait for the DB before migrating/starting
if [[ -n "${DATABASE_URL:-}" ]]; then
  echo "Waiting for database to be reachable..."
  python - <<'PY'
import os, time
from urllib.parse import urlparse
import socket
u = urlparse(os.environ["DATABASE_URL"].replace("+psycopg2",""))
host, port = u.hostname, u.port or 5432
for i in range(60):
    try:
        with socket.create_connection((host, port), timeout=2):
            print("DB is reachable")
            break
    except OSError:
        time.sleep(1)
else:
    raise SystemExit("DB not reachable after 60s")
PY
fi

# Run migrations if provided
if [[ -n "${MIGRATION_CMD:-}" ]]; then
  echo "Running migrations: $MIGRATION_CMD"
  eval "$MIGRATION_CMD"
fi

echo "Starting app: $*"
exec "$@"
