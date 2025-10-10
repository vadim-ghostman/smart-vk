#!/bin/bash
set -e

echo "Waiting for database to be ready..."
sleep 2

echo "Running database migrations..."
alembic upgrade head

echo "Initializing default roles..."
python -m app.db.init_db

echo "Creating default admin user..."
python -m app.db.create_admin

echo "Starting application..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
