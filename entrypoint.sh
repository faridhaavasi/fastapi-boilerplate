#!/bin/sh
set -e

alembic upgrade head
exec fastapi run main.py --host 0.0.0.0 --port 8000
