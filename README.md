# YAMA
Yet Another Messaging App. Whatsapp clone POC using Python FastAPI, GO, Kafka, Redis, and PostgreSQL

```
# Start databases
docker-compose up -d

# Copy env template
cp .env.example .env

# Run FastAPI
uvicorn app.main:app --reload

```
## Tech Stack Rationale

### Database Driver: asyncpg (not psycopg2)
**Why asyncpg?**
- Native async/await support - works seamlessly with FastAPI's async architecture
- 3-5x faster than psycopg2 in benchmarks ([source](https://github.com/MagicStack/asyncpg#performance))
- Non-blocking I/O critical for handling 100K-1M concurrent users
- Direct protocol implementation (no libpq dependency)

**Trade-off**: psycopg2 has wider ecosystem support, but asyncpg's performance is essential for real-time messaging at scale.
