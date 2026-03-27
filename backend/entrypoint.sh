#!/usr/bin/sh
set -eu

echo "[entrypoint] waiting for db at db:3306 ..."
/wait-for-it.sh db:3306 -t 60 -- echo "[entrypoint] Database is up"

alembic upgrade head

echo "[entrypoint] starting uvicorn ..."
exec uvicorn main:app --host 0.0.0.0 --port 8000 --reload