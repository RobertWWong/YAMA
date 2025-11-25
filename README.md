# YAMA
Yet Another Messaging App. Whatsapp clone POC using Python FastAPI, GO, Kafka, Redis, and PostgreSQL

## Quick Start

```bash
# Start databases
docker-compose up -d

# Copy env template
cp .env.example .env

# Run migrations
.venv/bin/alembic upgrade head

# Run FastAPI (activate venv first)
.venv/bin/uvicorn app.main:app --reload
```

## Developer Documentation

See [DEVELOPERS.md](DEVELOPERS.md) for:
- Database access (psql, GUI clients)
- Migration workflows and best practices
- Troubleshooting guides

## Tech Stack

- **Backend**: Python FastAPI (async/await)
- **Database**: PostgreSQL with asyncpg driver
- **Cache/Pub-Sub**: Redis
- **Storage**: S3 for media files
- **Auth**: Firebase Auth

## Tech Stack Rationale

### Database Driver: asyncpg (not psycopg2)
**Why asyncpg?**
- Native async/await support - works seamlessly with FastAPI's async architecture
- 3-5x faster than psycopg2 in benchmarks ([source](https://github.com/MagicStack/asyncpg#performance))
- Non-blocking I/O critical for handling 100K-1M concurrent users
- Direct protocol implementation (no libpq dependency)

**Trade-off**: psycopg2 has wider ecosystem support, but asyncpg's performance is essential for real-time messaging at scale.
