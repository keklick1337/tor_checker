#!/bin/bash
set -e

echo "Starting Celery Beat..."

# Wait for PostgreSQL
echo "Waiting for PostgreSQL..."
until pg_isready -h postgres -U tor_user -d tor_checker > /dev/null 2>&1; do
  sleep 2
done
echo "PostgreSQL is ready"

# Wait for Redis
echo "Waiting for Redis..."
until redis-cli -h redis ping > /dev/null 2>&1; do
  sleep 2
done
echo "Redis is ready"

# Wait for worker to be ready
sleep 10

echo "Starting Celery beat scheduler..."
exec celery -A celery_app.celery beat --loglevel=info
