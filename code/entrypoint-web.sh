#!/bin/bash
set -e

echo "Starting TOR Checker Web Service..."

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

# Initialize database and fetch initial data
echo "Initializing database and fetching TOR data..."
python << 'PYEOF'
from models import init_db
from parser import fetch_and_parse
from services import update_tor_nodes
from config import Config

init_db(Config.SQLALCHEMY_DATABASE_URI)

print('Fetching TOR exit addresses...')
try:
    nodes = fetch_and_parse(Config.TOR_EXIT_URL)
    print(f'Fetched {len(nodes)} nodes')
    stats = update_tor_nodes(nodes)
    print(f'Stats: {stats}')
except Exception as e:
    print(f'Initial fetch failed (will retry via celery): {e}')
PYEOF

echo "Starting web server..."
exec python server.py
