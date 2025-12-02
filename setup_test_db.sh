#!/bin/bash
# Setup test database

# Create test database if it doesn't exist
docker exec yama_postgres_1 psql -U yama -tc "SELECT 1 FROM pg_database WHERE datname = 'yama_test'" | grep -q 1 || \
docker exec yama_postgres_1 psql -U yama -c "CREATE DATABASE yama_test;"

# Run migrations on test database
export DATABASE_URL="postgresql+asyncpg://yama:yama_dev@localhost:5434/yama_test"
.venv/bin/alembic upgrade head

echo "Test database setup complete!"
